from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 def markup(f): return re.sub(r'<script\b[^>]*>.*?</script>','',(root/f).read_text(),flags=re.S)
 def script(f): p.add_script_tag(path=str(root/'assets'/f))
 p.set_content(markup('offline-nav.html'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn,err){window.fakeGPS=fn;window.fakeError=err;return 1},clearWatch(){}}});window.spoken=[];Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{speaking:false,getVoices:()=>[{lang:"en-MY",localService:true}],speak(u){spoken.push(u.text)},cancel(){}}});window.SpeechSynthesisUtterance=function(text){this.text=text};}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js']:script(f)
 p.evaluate('''()=>OfflineNav.save(localStorage,{mode:'drive',from:'A',to:'D',points:[[101.7,3.1],[101.701,3.1],[101.702,3.1],[101.703,3.1]],steps:[{point:[101.701,3.1],instruction:'First turn'},{point:[101.702,3.1],instruction:'Second turn'},{point:[101.703,3.1],instruction:'End'}],target:[101.703,3.1]})''')
 script('offline-nav-ui.js');p.get_by_role('button',name='Open route').click();p.locator('#routeVoice').check();p.locator('#gpsStart').click();p.evaluate('''()=>{window.t=Date.now()-3000;fakeGPS({coords:{longitude:101.7,latitude:3.1,accuracy:5},timestamp:t})}''');assert 'First turn' in p.locator('#routeNext').inner_text();assert 'Second turn' in p.locator('#routeUpcoming').inner_text();assert p.evaluate('spoken.length')==1;assert '#replan=' in p.locator('#routeReplan').get_attribute('href');p.locator('#routeRepeat').click();assert p.evaluate('spoken.length')==2;p.evaluate('fakeError({code:2})');assert p.locator('#routeRepeat').is_disabled();assert not p.locator('#routeUpcoming').inner_text();p.locator('#gpsStop').click()
 p.set_content(markup('offline-rail.html'))
 for f in ['rail-backup.js','ktm-offline.js','offline-rail-ui.js']:script(f)
 p.locator('#railFrom').select_option('KTMNP:0');p.locator('#railTo').select_option('KTMNI:12');p.locator('#railPlan').click();assert 'Ipoh' in p.locator('#railOutput').inner_text();p.locator('#railFrom').select_option('KTMSJ:0');p.locator('#railTo').select_option('KTMSP:1');p.locator('#railPlan').click();assert 'Pasir Gudang' in p.locator('#railOutput').inner_text();assert not errors,errors;b.close()
print('V74 simulated saved-route voice, next maneuvers, recovery link and regional KTM selection passed')
