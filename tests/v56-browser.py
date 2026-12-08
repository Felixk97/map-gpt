from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html+'<div id="results"></div>');page.evaluate('''()=>{window.clock=Date.now();Date.now=()=>clock;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 2},clearWatch(){}}});window.emit=(x,y,acc=8)=>{clock+=6000;fix({timestamp:clock,coords:{longitude:x,latitude:y,accuracy:acc}})};window.speechSynthesis={speaking:false,pending:false,cancel(){},speak(){},getVoices(){return[]}};window.calls=0;window.updated=0;}''')
 for f in ['transit-guide.js','passenger-upgrades.js','lanes.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{window.j={walkingOnly:true,legs:[{kind:'walk',from:'A',to:'B',routeGeometry:[[101,3],[101.01,3]],walkSteps:[{point:[101.005,3],instruction:'Continue'}],routedDistance:1,routedMinutes:15,walkProfile:'wheelchair'}]};TransitGuide.attach(j,document.getElementById('results'),()=>{},null,{refreshWalk:async(point)=>{calls++;return {routeGeometry:[point,[101.01,3]],walkSteps:[{point:[101.01,3],instruction:'Updated path'}],routedDistance:1.2,routedMinutes:20,walkProfile:'wheelchair'}},onWalkUpdate(){updated++}})}''')
 page.get_by_text('Start step-by-step journey').click();page.locator('#tgAccessibility summary').click();page.locator('#tgLargeText').check();page.locator('#tgContrast').check();assert page.locator('#transitGuide').evaluate('(e)=>e.classList.contains("tg-large")&&e.classList.contains("tg-contrast")');page.locator('#tgPace').select_option('1.5');page.locator('#tgAutoWalk').check();page.locator('#tgGPS').click()
 page.evaluate('emit(101.002,3.0015,70)');page.evaluate('emit(101.002,3.0015,70)');assert page.evaluate('calls')==0
 page.evaluate('emit(101.002,3.0015)');assert page.evaluate('calls')==0;page.evaluate('emit(101.002,3.0015)');page.wait_for_function('updated===1');assert page.evaluate('calls')==1;assert page.locator('#tgWalkInstruction').inner_text()=='Updated path';assert page.evaluate('j.legs[0].walkProfile')=='wheelchair';assert 'updated' in page.locator('#tgWalkUpdate').inner_text();page.locator('#tgStop').click();assert not errors,errors;b.close()
print('V56 simulated mobile: contrast, large text, GPS quality gating, automatic route update and wheelchair profile preserved')
