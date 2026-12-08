from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html+'<div id="results"></div>');page.evaluate('''()=>{window.clock=Date.now();Date.now=()=>clock;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 2},clearWatch(){}}});window.emit=(x,acc=8)=>{clock+=4000;fix({timestamp:clock,coords:{longitude:x,latitude:3,accuracy:acc}})};window.speechSynthesis={speaking:false,pending:false,cancel(){},speak(){},getVoices(){return[]}}}''')
 for f in ['transit-guide.js','passenger-upgrades.js','lanes.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>TransitGuide.attach({legs:[{kind:'rail',route:'Test line',from:'A',to:'C',direction:'C',stops:['A','B','C'],stopCoords:[[101,3],[101.01,3],[101.02,3]]}]},document.getElementById('results'),()=>{})''')
 page.get_by_text('Start step-by-step journey').click();page.locator('#tgNext').click();page.locator('#tgGPS').click();page.evaluate('emit(101.01)');assert 'awaiting GPS' in page.locator('#tgStopProgress').inner_text();page.evaluate('emit(101.01)');assert 'Last GPS-observed stop: B' in page.locator('#tgStopProgress').inner_text();assert '1 planned stop(s) remaining' in page.locator('#tgStopProgress').inner_text();page.locator('#tgStop').click()
 page.evaluate('''()=>{document.getElementById('results').replaceChildren();TransitGuide.attach({legs:[{kind:'walk',from:'A',to:'B',routeGeometry:[[101,3],[101.01,3]],walkSteps:[{point:[101.005,3],instruction:'Continue'}],routedDistance:1,routedMinutes:15}]},document.getElementById('results'),()=>{})}''');page.get_by_text('Start step-by-step journey').click();assert page.locator('#tgWalkingTools').is_visible();page.locator('#tgGPS').click();page.evaluate('emit(101)');page.wait_for_timeout(1100);assert 'Mapped path ahead: E' in page.locator('#tgWalkHeading').inner_text();assert not errors,errors;b.close()
print('V54 simulated phone: GPS-observed stop progression and walking heading tools passed')
