from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import re,json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,accept_downloads=True);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-nav.html').read_text(),flags=re.S))
 p.evaluate('''()=>{const store=()=>{const data={};return {getItem:k=>data[k]||null,setItem:(k,v)=>data[k]=v,removeItem:k=>delete data[k]}};Object.defineProperty(window,'localStorage',{configurable:true,value:store()});Object.defineProperty(window,'sessionStorage',{configurable:true,value:store()});Object.defineProperty(navigator,'onLine',{configurable:true,value:false});Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(){window.gpsStarted=true;return 1},clearWatch(){}}});}''')
 for f in ['lanes.js','smart-tools.js','offline-nav.js','gps-recovery.js','offline-area.js','offline-cues.js','offline-replan.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const r=OfflineNav.save(localStorage,{mode:'drive',from:'Start',to:'Recovered destination',points:[[101.699,3.1],[101.7,3.1]]});sessionStorage.setItem('marauder.offline.resume.v81',JSON.stringify({id:r.id,time:Date.now()}))}''');p.add_script_tag(path=str(root/'assets'/'offline-nav-ui.js'));assert 'Recovered destination' in p.locator('#routeName').inner_text();assert not p.evaluate('!!window.gpsStarted');assert p.evaluate("sessionStorage.getItem('marauder.offline.resume.v81')===null")
 q=b.new_page(viewport={'width':390,'height':844},accept_downloads=True);q.on('pageerror',lambda e:errors.append(str(e)));q.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline.html').read_text(),flags=re.S));q.evaluate('''()=>{const raw={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>raw[k]||null,setItem:(k,v)=>raw[k]=v}})}''');
 for f in ['transit-guide.js','offline-journey.js']:q.add_script_tag(path=str(root/'assets'/f))
 q.evaluate('''()=>OfflineJourney.save(localStorage,{legs:[{kind:'rail',route:'MRT',from:'Alpha',to:'Beta',direction:'North',boardingPlatform:'2',alightingPlatform:'1',stops:['Alpha','Beta'],stopCoords:[[101,3],[101.01,3]]}]})''');q.add_script_tag(path=str(root/'assets'/'offline-viewer.js'))
 with q.expect_download() as d:q.get_by_role('button',name='Export for Android').click()
 data=json.loads(d.value.path().read_text());assert data['kind']=='marauder-transit-journey';assert data['journey']['legs'][0]['boardingPlatform']=='2';assert data['journey']['legs'][0]['diagram']['stations'][-1]['name']=='Beta';assert not errors,errors;b.close()
print('V81 simulated phone recovery and Android transit export passed')
