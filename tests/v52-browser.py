from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html+'<div id="results"></div>');page.evaluate('''()=>{window.clock=Date.now();Date.now=()=>clock;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 2},clearWatch(){}}});window.emit=(x,acc=8)=>{clock+=5000;fix({timestamp:clock,coords:{longitude:x,latitude:3,accuracy:acc}})}}''')
 for f in ['transit-guide.js','passenger-upgrades.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>TransitGuide.attach({legs:[{kind:'rail',route:'MRT Kajang Line',from:'Bukit Bintang',to:'TRX',direction:'Kajang',boardingPlatform:'1',stops:['Bukit Bintang','TRX'],stopCoords:[[101,3],[101.02,3]],followingStops:[{name:'Cochrane',coord:[101.03,3]}]}]},document.getElementById('results'),p=>window.replanned=p,()=>{})''')
 page.get_by_text('Start step-by-step journey').click();assert 'Public toilets' in page.locator('#tgExtras').inner_text();assert 'Carriage position not documented' in page.locator('#tgExtras').inner_text();page.locator('#tgGPS').click();page.locator('#tgNext').click();page.evaluate('emit(101.03,80);emit(101.03,80)');assert page.locator('#tgMissed').is_hidden();page.evaluate('emit(101.03)');assert page.locator('#tgMissed').is_hidden();page.evaluate('emit(101.03)');assert 'Cochrane' in page.locator('#tgMissedText').inner_text();page.locator('#tgMissedReplan').click();assert page.evaluate('replanned[0]')==101.03;assert page.locator('#transitGuide').is_hidden();assert not errors,errors
 page.set_content(re.sub(r'<script.*?</script>','',(p/'stations.html').read_text(),flags=re.S));
 for f in ['transit-guide.js','passenger-upgrades.js','station-directory-ui.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','station-fare-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.locator('#erlFrom').select_option('Putrajaya & Cyberjaya');page.locator('#erlTo').select_option('KLIA T2');assert 'RM 9.40' in page.locator('#erlFare').inner_text();page.locator('#search').fill('Hospital Kuala Lumpur');page.locator('#results summary').click();assert 'Public toilets' in page.locator('#results').inner_text();assert page.evaluate('document.documentElement.scrollWidth<=innerWidth');assert not errors,errors;b.close()
print('V52 mobile: station facilities, unknown carriage fallback, missed-stop warning, replanning and ERL fare calculator passed')
