from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(6000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});}''')
 for f in ['lanes','smart-tools','offline-nav','gps-recovery','offline-area','offline-cues','offline-replan','region-pack','shared-map-store','offline-main-map','destination-access','parked-vehicle','parking-journey']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{for(const mode of ['walk','drive']) OfflineNav.save(localStorage,{mode,from:mode==='drive'?'Start road':'Parking',to:'Test destination',points:[[101.698,3.1],[101.699,3.101]],steps:[]});}''')
 p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'));assert p.locator('.saved-route-card').count()==2;assert p.locator('.saved-route-card svg polyline').count()==2
 p.locator('#routeModeFilter').select_option('drive');assert p.locator('.saved-route-card').count()==1;p.locator('#routeFilter').fill('not a road');assert p.locator('.saved-route-card').count()==0;p.locator('#routeFilter').fill('Start');assert p.locator('.saved-route-card').count()==1
 p.locator('.saved-route-primary').click();assert p.locator('#routeDetail').is_visible();assert p.locator('#parkingJourneyPanel').is_visible();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors
 p.locator('#routeClose').click();p.screenshot(path='/mnt/data/RC80-saved-routes-mobile.png',full_page=True);b.close()
 print('PASS: saved route card, true route geometry, search, transport filter, route open, parking panel, mobile overflow')
