from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':360,'height':780});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});window.clock=Date.now();Date.now=()=>clock;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb,err){window.fix=cb;return 1},clearWatch(){}}});window.emit=(dt=1500,lon=101.7002,lat=3.1005,speed=0)=>{clock+=dt;fix({timestamp:clock,coords:{longitude:lon,latitude:lat,accuracy:5,speed}})}}''')
 for f in ['lanes','smart-tools','offline-nav','gps-recovery','offline-area','offline-cues','offline-replan']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{OfflineNav.save(localStorage,{mode:'drive',from:'A',to:'B',points:[[101.7,3.1],[101.701,3.1]],target:[101.702,3.1],steps:[]});window.calls=0;OfflineReplan.maps=async()=>[];OfflineReplan.plan=(r,f)=>{calls++;return {route:{mode:'drive',from:'Current',to:r.to,points:[f.coord,r.target],target:r.target,steps:[]},distance:200,startGap:0,endGap:0}}}''')
 p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'));p.get_by_role('button',name='Open route').click();assert p.locator('#routePic line[stroke-dasharray]').count()==1;assert 'Dashed line is not a route' in p.locator('#routeDestinationNote').inner_text();assert p.locator('.route-guidance-panel').bounding_box()['y']<p.locator('#routePic').bounding_box()['y'];assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.locator('#routeAutoPreview').check();p.locator('#gpsStart').click();p.evaluate('emit(4000,101.7002,3.1005,5);emit(4000,101.7002,3.1005,5);emit(4000,101.7002,3.1005,5)');assert p.evaluate('calls')==0;assert p.locator('#routeLocalReplan').is_disabled()
 p.evaluate('emit(4000);emit(4000);emit(4000)');p.wait_for_function('calls===1');assert p.locator('#routeAcceptReplan').is_visible();p.evaluate('emit(1500,101.7002,3.1,0)');assert p.locator('#routeAcceptReplan').is_hidden()
 # New manual stationary preview; stopping GPS must remove it.
 p.locator('#routeLocalReplan').click();p.wait_for_function('calls===2');assert p.locator('#routeAcceptReplan').is_visible();p.locator('#gpsStop').click();assert p.locator('#routeAcceptReplan').is_hidden();assert p.evaluate('OfflineNav.read(localStorage).length===1');assert not errors,errors;b.close()
print('PASS: mobile route gap, moving vehicle preview rejection, stationary preview, return/stop invalidation (mock route planner)')
