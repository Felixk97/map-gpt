from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(){window.gpsStarted=true;return 1},clearWatch(){}}});}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','offline-area.js','offline-cues.js','offline-replan.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''async()=>{const points=[[101.699,3.1],[101.7,3.1]];OfflineNav.save(localStorage,{mode:'drive',from:'Old',to:'Other',points});const r=await OfflineNav.saveForHandoff(localStorage,{mode:'walk',from:'Start',to:'Chosen destination',points},async()=>true);location.hash='open='+r.id;}''')
 p.add_script_tag(path=str(root/'assets'/'offline-nav-ui.js'));assert p.locator('#routeDetail').is_visible();assert 'Chosen destination' in p.locator('#routeName').inner_text();assert 'Start GPS' in p.locator('#gpsStatus').inner_text();assert not p.evaluate('!!window.gpsStarted');assert not errors,errors;b.close()
print('V80 simulated phone handoff opens exact saved route without starting GPS')
