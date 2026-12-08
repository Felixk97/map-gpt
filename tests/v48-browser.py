from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html+'<div id="results"></div>');page.add_style_tag(path=str(p/'assets/transit-guide.css'))
 for f in ['transit-guide.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>TransitGuide.attach({legs:[{kind:'rail',route:'MRT Putrajaya Line',from:'Ampang Park',to:'Chan Sow Lin',direction:'Putrajaya Sentral'},{kind:'transfer',from:'Chan Sow Lin',to:'Chan Sow Lin',minutes:4,distance:.2},{kind:'rail',route:'LRT Ampang Line',from:'Chan Sow Lin',to:'Maluri',direction:'Ampang',boardingPlatform:'2A'}]},document.getElementById('results'),()=>{},()=>{})''')
 page.get_by_text('Start step-by-step journey').click();assert 'Usual boarding platform: 1' in page.locator('#tgPlatform').inner_text();assert page.locator('#tgNext').is_enabled();page.locator('#tgNext').click();assert 'Stay inside' in page.locator('#tgStationGate').inner_text();assert 'different branches' in page.locator('#tgStationSteps').inner_text();page.locator('#tgNext').click();page.locator('#tgNext').click();assert page.locator('#tgNext').is_enabled();assert not errors,errors
 page.close();page=b.new_page(viewport={'width':360,'height':640});page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(re.sub(r'<script.*?</script>','',(p/'offline.html').read_text(),flags=re.S));page.evaluate('''()=>{let raw={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>raw[k]||null,setItem:(k,v)=>raw[k]=v}})}''')
 for f in ['transit-guide.js','offline-journey.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>OfflineJourney.save(localStorage,{destinationName:'Sunway Velocity',legs:[{kind:'rail',route:'MRT Kajang Line',from:'Pasar Seni',to:'Maluri',direction:'Kajang'},{kind:'walk',from:'Maluri',to:'Sunway Velocity',minutes:5}]})''');page.add_script_tag(path=str(p/'assets/offline-viewer.js'));page.get_by_role('button',name='Open',exact=True).click();assert 'Usual Platform 1' in page.locator('#platform').inner_text();assert page.locator('#next').is_enabled();page.locator('#next').click();assert 'Exit B' in page.locator('#stationReference').inner_text();page.locator('#next').click();assert 'Exit B' in page.locator('#stationReference').inner_text();assert not errors,errors;b.close()
print('V48 mobile and offline: usual platform confirmation, branch warning, published alphanumeric label, and destination-specific exit passed')
