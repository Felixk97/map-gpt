from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html+'<div id="results"></div>');page.add_style_tag(path=str(p/'assets/transit-guide.css'))
 for f in ['transit-guide.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>TransitGuide.attach({legs:[{kind:'rail',route:'MRT Kajang Line',from:'Bukit Bintang',to:'TRX',direction:'Kajang',boardingPlatform:'1'},{kind:'transfer',from:'TRX',to:'TRX',minutes:4},{kind:'rail',route:'MRT Putrajaya Line',from:'TRX',to:'Chan Sow Lin',direction:'Putrajaya Sentral',boardingPlatform:'3'}]},document.getElementById('results'),()=>{},()=>{})''')
 page.get_by_text('Start step-by-step journey').click();assert 'B2' in page.locator('#tgStationSteps').inner_text();page.locator('#tgNext').click();assert page.locator('#tgTitle').inner_text()=='Get off at TRX';assert 'same level (B5)' in page.locator('#tgStationSteps').inner_text();assert 'Stay inside' in page.locator('#tgStationGate').inner_text();page.locator('#tgNext').click();assert 'Change MRT lines' in page.locator('#tgStationTitle').inner_text();page.locator('#tgNext').click();assert 'platform 3' in page.locator('#tgStationSteps').inner_text();assert page.locator('#tgNext').is_enabled();assert not errors,errors;b.close()
print('V47 simulated phone: boarding level, ride reminder, after-getting-off transfer card, connecting platform and confirmation passed')
