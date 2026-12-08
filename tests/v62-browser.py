from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<div class="app"><aside class="sidebar">Search</aside><div class="map-wrap"><div id="map">Map</div><section id="transitGuide" class="transit-guide"><header>Guide</header><div id="tgTitle">Walk</div><button id="tgRepeat">Repeat</button><button id="tgWalkNext">Next</button><button id="tgGPS">GPS</button></section></div></div>');page.add_style_tag(path=str(p/'assets/transit-guide.css'))
 for f in ['lanes.js','transit-guide.js','walk-dashboard.js','walk-dashboard-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{window.line=[[101,3],[101.001,3],[101.001,3.001],[101.002,3.001]];window.leg={routeGeometry:line,arrivalTarget:line[3],routedMinutes:5,walkSteps:[{point:line[1],instruction:'Turn left'},{point:line[2],instruction:'Turn right'},{point:line[3],instruction:'Arrive'}]};window.calls=[];window.WalkMapView={resize(){},north(){calls.push('north')},follow(p,b){calls.push(b)}};window.say=[];window.update=(coord,time,accuracy=3)=>WalkDashboardUI.render({phase:'walk',leg},0,{coord,accuracy,timestamp:time},{speak:(k,m)=>{say.push(m);return true}});update([101.0005,3],Date.now());}''')
 assert page.locator('#wdNext li').count()==2;assert page.locator('#wdDiagram svg').count()==1
 page.get_by_role('button',name='Full-screen walking').click();assert page.locator('.app.walk-fullscreen').count()==1;assert not page.locator('.sidebar').is_visible()
 page.get_by_role('button',name='Follow walking direction').click();page.evaluate('''()=>{update([101.0005,3],Date.now()-10000);update([101.00065,3],Date.now());}''');assert page.evaluate('calls.some(x=>typeof x==="number" && Math.abs(x-90)<1)')
 page.evaluate('''()=>update([101.0019,3.001],Date.now())''');assert 'Final approach' in page.locator('#wdArrival').inner_text();assert page.locator('a[href="tel:999"]').count()==1
 page.evaluate('''()=>WalkDashboardUI.render({phase:'ride'},0,null)''');assert page.locator('.app.walk-fullscreen').count()==0;assert not page.locator('#walkDashboard').is_visible();assert not errors,errors;b.close()
print('V62 mocked phone: full screen, upcoming turns, diagram, heading rotation, final approach and exit passed')
