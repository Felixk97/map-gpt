from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':360,'height':780});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S));p.add_style_tag(path=str(root/'assets/offline-nav.css'))
 p.evaluate('''()=>{const data={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}});Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 1},clearWatch(){}}});}''')
 for f in ['lanes','smart-tools','offline-nav','gps-recovery','offline-area','offline-cues','offline-replan','region-pack','shared-map-store','offline-main-map','destination-access']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{OfflineNav.save(localStorage,{mode:'drive',from:'A',to:'B',points:[[101.7,3.1],[101.701,3.1]],target:[101.702,3.1],steps:[]});const area=OfflineArea.normalize({mapDetailVersion:2,elements:[{type:'node',id:1,lon:101.7022,lat:3.1,tags:{amenity:'parking',name:'Test parking'}},{type:'node',id:2,lon:101.7021,lat:3.1,tags:{entrance:'emergency',name:'Fire exit'}}]},[101.702,3.1],4000,'Fixture');OfflineReplan.maps=async()=>[area];OfflineMainMap.library=()=>({list:async()=>[]});}''')
 p.add_script_tag(path=str(root/'assets/offline-nav-ui.js'));p.get_by_role('button',name='Open route').click();p.locator('#destinationAccessPanel summary').click();p.locator('#destinationAccessSearch').click();p.wait_for_function("document.querySelector('#destinationAccessResults').textContent.includes('Test parking')");assert 'Fire exit' not in p.locator('#destinationAccessResults').inner_text();assert 'straight-line' in p.locator('#destinationAccessResults').inner_text();assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
 p.evaluate('''()=>{OfflineReplan.maps=()=>new Promise(r=>window.finishAccess=r)}''');p.locator('#destinationAccessSearch').click();p.wait_for_function('typeof finishAccess==="function"');p.locator('#routeClose').click();p.evaluate('finishAccess([])');p.get_by_role('button',name='Open route').click();assert p.locator('#destinationAccessResults').inner_text()=='';assert not p.locator('#destinationAccessSearch').is_disabled();assert not errors,errors;b.close()
print('PASS: saved destination parking references, emergency-exit exclusion, narrow layout and canceled stale search (mock storage)')
