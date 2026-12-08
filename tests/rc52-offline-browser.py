from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});window.clock=Date.now();Date.now=()=>clock;window.spoken=[];window.cancels=0;window.voices=[{lang:'en-GB',localService:false}];Object.defineProperty(window,'speechSynthesis',{value:{speaking:false,pending:false,getVoices:()=>voices,speak:u=>spoken.push({local:u.voice.localService,text:u.text}),cancel:()=>cancels++}});window.SpeechSynthesisUtterance=function(t){this.text=t};Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb,err){window.fix=cb;window.fail=err;return 1},clearWatch(){}}});window.emit=(dt=1500)=>{clock+=dt;fix({timestamp:clock,coords:{longitude:101.7,latitude:3.1,accuracy:5,speed:0}})}}''')
 for f in ['lanes','smart-tools','offline-nav','gps-recovery']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>OfflineNav.save(localStorage,{mode:'drive',from:'A',to:'B',points:[[101.7,3.1],[101.701,3.1],[101.701,3.101]],steps:[{point:[101.701,3.1],instruction:'Mapped bend left'},{point:[101.701,3.101],instruction:'End'}]})''')
 p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'));p.get_by_role('button',name='Open route').click();p.locator('#routeVoice').check();p.locator('#gpsStart').click();p.evaluate('emit()');assert p.locator('#routeCueDiagram').is_visible();assert 'no verified lanes' in p.locator('#routeCueDiagram').inner_text();assert 'No on-device English voice' in p.locator('#routeVoiceStatus').inner_text();assert p.evaluate('spoken.length')==0
 p.evaluate("voices.push({lang:'en-MY',localService:true});emit()");assert p.evaluate('spoken.length===1 && spoken[0].local');p.evaluate('emit()');assert p.evaluate('spoken.length')==1
 p.evaluate('fail({code:2})');assert p.locator('#routeCueDiagram').is_hidden();assert p.locator('#routeRepeat').is_disabled();p.evaluate('emit()');assert p.locator('#routeCueDiagram').is_hidden();p.evaluate('emit()');assert p.locator('#routeCueDiagram').is_visible();assert p.evaluate('spoken.length')==2
 p.locator('#gpsStop').click();assert p.locator('#routeCueDiagram').is_hidden();assert not errors,errors;b.close()
print('PASS: offline junction schematic, remote-only voice rejection, local voice retry, duplicate suppression and GPS recovery reannouncement')
