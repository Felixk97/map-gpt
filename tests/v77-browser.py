from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
 p.evaluate("""()=>{const data={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v}});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(fn,err){window.fakeGPS=fn;return 1},clearWatch(){}}});}""")
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','offline-area.js','offline-cues.js','offline-replan.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate("""()=>{const a=[101.699,3.1],b=[101.7,3.1],c=[101.701,3.1],d=[101.7,3.101];const way=(id,nodes,points)=>({type:'way',id,nodes,tags:{highway:'residential'},geometry:points.map(([lon,lat])=>({lon,lat}))});const map=OfflineArea.normalize({elements:[way(1,[1,2,3],[a,b,c]),way(2,[4,2],[d,b])]},b,1000,'Test area');OfflineReplan.maps=async()=>[map];window.original=OfflineNav.save(localStorage,{mode:'drive',from:'A',to:'B',target:c,points:[a,b,c]});}""")
 p.add_script_tag(path=str(root/'assets'/'offline-nav-ui.js'));p.get_by_role('button',name='Open route').click();p.locator('#gpsStart').click();p.locator('#routeAutoPreview').check()
 p.evaluate("""()=>{const now=Date.now();for(const dt of [-9000,-5000,0])fakeGPS({coords:{longitude:101.7,latitude:3.101,accuracy:5,speed:0,heading:0},timestamp:now+dt});}""")
 p.locator('#routeAcceptReplan').wait_for(state='visible');assert 'Original route is unchanged' in p.locator('#routeReplanStatus').inner_text();assert p.evaluate('OfflineNav.read(localStorage)[0].id===original.id');p.locator('#routeAcceptReplan').click();assert 'Replacement saved' in p.locator('#routeReplanStatus').inner_text();assert p.evaluate("OfflineNav.read(localStorage)[0].mode==='drive' && OfflineNav.read(localStorage)[0].id!==original.id");assert not errors,errors;b.close()
print('V77 automatic offline recovery preview, explicit acceptance and profile retention passed')
