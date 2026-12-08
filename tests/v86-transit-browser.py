from pathlib import Path
import sys
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
html=re.search(r'<section id="transitGuide".*?</section>(?=<div id="navJunctionBubble")',(p/'index.html').read_text(),re.S).group()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html+'<div id="results"></div>');page.add_style_tag(path=str(p/'assets/transit-guide.css'));page.add_style_tag(path=str(p/'assets/interface-v86.css'))
 for f in ['transit-guide.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>TransitGuide.attach({legs:[{kind:'rail',route:'LRT Sri Petaling Line',from:'Putra Heights',to:'Hang Tuah',direction:'Sentul Timur'},{kind:'transfer',from:'Hang Tuah',to:'Hang Tuah',minutes:4,distance:.2},{kind:'rail',route:'KL Monorail',from:'Hang Tuah',to:'Imbi',direction:'Titiwangsa'}]},document.getElementById('results'),()=>{},()=>{})''')
 page.get_by_text('Start step-by-step journey').click();page.screenshot(path=str(Path(sys.argv[1])/'platform-simulated.png')) if len(sys.argv)>1 else None;assert 'Usual boarding platform: 1B' in page.locator('#tgPlatform').inner_text();assert page.locator('#tgNext').is_enabled();page.locator('#tgNext').click();assert 'Stay inside' in page.locator('#tgStationGate').inner_text();assert 'Monorail connection' in page.locator('#tgStationSteps').inner_text();page.locator('#tgNext').click();page.locator('#tgNext').click();assert page.locator('#tgNext').is_enabled();assert not errors,errors
 page.close();page=b.new_page(viewport={'width':360,'height':640});page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(re.sub(r'<script.*?</script>','',(p/'offline.html').read_text(),flags=re.S));page.evaluate('''()=>{let raw={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>raw[k]||null,setItem:(k,v)=>raw[k]=v}})}''')
 for f in ['transit-guide.js','offline-journey.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>OfflineJourney.save(localStorage,{destinationName:'The Gardens Mall',legs:[{kind:'rail',route:'LRT Kelana Jaya Line',from:'Putra Heights',to:'Abdullah Hukum',direction:'Gombak'},{kind:'walk',from:'Abdullah Hukum',to:'The Gardens Mall',minutes:5}]})''');page.add_script_tag(path=str(p/'assets/offline-viewer.js'));page.get_by_role('button',name='Open',exact=True).click();assert 'Usual Platform 1A' in page.locator('#platform').inner_text();assert page.locator('#next').is_enabled();page.locator('#next').click();assert 'KL Eco City / Mid Valley link' in page.locator('#stationReference').inner_text();page.locator('#next').click();assert 'KL Eco City / Mid Valley link' in page.locator('#stationReference').inner_text();assert not errors,errors;b.close()
print('V49 mobile and offline: terminal platform labels, Hang Tuah transfer and Abdullah Hukum mall link passed')
