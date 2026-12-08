from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
 p.evaluate('''()=>{const store=()=>{const data={};return {getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}};Object.defineProperty(window,'localStorage',{configurable:true,value:store()});Object.defineProperty(window,'sessionStorage',{configurable:true,value:store()});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(){window.gpsStarted=true;return 1},clearWatch(){}}});}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','offline-area.js','offline-cues.js','offline-replan.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const r=OfflineNav.save(localStorage,{mode:'drive',from:'Origin',to:'V83 restored route',points:[[101.699,3.1],[101.7,3.1]],drivingOptions:{motorway:true,allowToll:true}});OfflineNav.rememberRecovery(localStorage,r);window.original=localStorage.getItem(OfflineNav.RECOVERY)}''');p.add_script_tag(path=str(root/'assets'/'offline-nav-ui.js'))
 assert 'V83 restored route' in p.locator('#routeName').inner_text();assert not p.evaluate('!!window.gpsStarted');assert p.evaluate('localStorage.getItem(OfflineNav.RECOVERY)===window.original');p.locator('#routeClose').click();assert p.evaluate('localStorage.getItem(OfflineNav.RECOVERY)===null');assert not errors,errors;b.close()
print('V83 simulated phone: durable route restoration, no silent GPS restart, explicit close clears checkpoint')
