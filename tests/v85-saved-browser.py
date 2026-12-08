from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
 p.evaluate('''()=>{const store=()=>{const data={};return {getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}};Object.defineProperty(window,'localStorage',{configurable:true,value:store()});Object.defineProperty(window,'sessionStorage',{configurable:true,value:store()});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn){window.fix=fn;window.starts=(window.starts||0)+1;return 1},clearWatch(){window.stops=(window.stops||0)+1}}});window.confirm=()=>true;}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','offline-area.js','offline-cues.js','offline-replan.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{let points=[[101.699,3.1],[101.7,3.1],[101.701,3.1]],alt=[101.699,3.1008];const map=OfflineArea.normalize({elements:[{type:'way',id:1,nodes:[4,1,2,3],tags:{highway:'footway'},geometry:[alt,...points].map(p=>({lon:p[0],lat:p[1]}))}]},points[1],1200,'test');OfflineReplan.maps=async()=>[map];const r=OfflineNav.save(localStorage,{mode:'walk',from:'Origin',to:'V85 test',points,target:points.at(-1)});OfflineNav.rememberRecovery(localStorage,r);window.fire=()=>window.fix({timestamp:Date.now(),coords:{longitude:alt[0],latitude:alt[1],accuracy:5,speed:0}});}''')
 p.add_script_tag(path=str(root/'assets'/'offline-nav-ui.js'));p.locator('#gpsStart').click();p.evaluate('fire()');p.locator('#routeLocalReplan').click();p.locator('#routeAcceptReplan').wait_for(state='visible');p.locator('#routeAcceptReplan').click();assert 'same GPS watcher' in p.locator('#routeReplanStatus').inner_text();assert p.evaluate('starts===1 && !window.stops');p.wait_for_timeout(50);p.evaluate('fire()');assert not errors,errors;b.close()
print('V85 saved viewer: offline route replacement retains GPS watcher and saved checkpoint')
