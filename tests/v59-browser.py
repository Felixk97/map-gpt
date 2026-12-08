from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']); page=b.new_page(viewport={'width':360,'height':640}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div id="landmarks"></div><div id="help"></div>')
 page.evaluate('''()=>{window.fetch=async()=>({ok:true,json:async()=>({elements:[{type:'node',id:1,lon:101.001,lat:3,tags:{highway:'crossing',kerb:'lowered'}},{type:'node',id:2,lon:101.0015,lat:3.0001,tags:{name:'Library',amenity:'library'}}]})})}''')
 for f in ['nawira.js','walk-landmarks.js','walk-landmarks-ui.js','access-journey.js','access-journey-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{window.leg={routeGeometry:[[101,3],[101.003,3]]};WalkLandmarksUI.render(leg,document.getElementById('landmarks'),null);AccessJourneyUI.render({legs:[{kind:'bus',from:'A',to:'B',route:'Bus 1',operator:'Rapid KL',boardingInfo:{vehicleWheelchair:'1',boardingWheelchair:'2'}}]},document.getElementById('help'))}''')
 page.get_by_text('Find nearby landmarks and crossings').click();page.get_by_text('Mapped pedestrian crossing',exact=False).wait_for();assert 'Kerb: lowered' in page.locator('#landmarks').inner_text();assert 'Library' in page.locator('#landmarks').inner_text()
 page.evaluate('''()=>WalkLandmarksUI.render(leg,document.getElementById('landmarks'),{coord:[101.0005,3],accuracy:8,timestamp:Date.now()})''');assert 'approximately' in page.locator('#landmarks [aria-live]').inner_text()
 page.evaluate('''()=>{leg.routeGeometry=[[101,3],[101.004,3]];WalkLandmarksUI.render(leg,document.getElementById('landmarks'),null)}''');assert 'Library' not in page.locator('#landmarks').inner_text()
 page.get_by_text('Step-free journey checks & assistance').click();assert 'published restriction' in page.locator('#help').inner_text();page.get_by_text('Show an assistance request to staff').click();page.get_by_label('Assistance request language').select_option('ms');assert 'Bolehkah' in page.locator('#help').inner_text();page.get_by_label('Assistance request language').select_option('zh');assert '请问' in page.locator('#help').inner_text();assert not errors,errors;b.close()
print('V59 simulated phone: landmark lookup, crossing detail, GPS preview, reroute invalidation, boarding flags and multilingual assistance passed')
