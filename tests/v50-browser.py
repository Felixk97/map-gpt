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
 page.evaluate('''()=>TransitGuide.attach({destinationName:'Sunway Pyramid',legs:[{kind:'rail',route:'LRT Kelana Jaya Line',from:'Start',to:'USJ 7',direction:'Putra Heights',boardingPlatform:'2'},{kind:'transfer',from:'USJ 7',to:'USJ7',distance:.1,minutes:5},{kind:'bus',route:'BRT Sunway Line',from:'USJ7',to:'Sunway Lagoon',direction:'Sunway-Setia Jaya'}]},document.getElementById('results'),()=>{},()=>{})''')
 page.get_by_text('Start step-by-step journey').click();page.locator('#tgNext').click();assert 'Stay inside' in page.locator('#tgStationGate').inner_text();assert 'BRT signs' in page.locator('#tgStationSteps').inner_text();page.locator('#tgNext').click();page.locator('#tgNext').click();page.locator('#tgNext').click();assert 'Pyramid' in page.locator('#tgStationSteps').inner_text();assert not errors,errors
 page.close();page=b.new_page(viewport={'width':360,'height':640});page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(re.sub(r'<script.*?</script>','',(p/'offline.html').read_text(),flags=re.S));page.evaluate('''()=>{let raw={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>raw[k]||null,setItem:(k,v)=>raw[k]=v}})}''')
 for f in ['transit-guide.js','offline-journey.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>OfflineJourney.save(localStorage,{destinationName:'Quill City Mall',legs:[{kind:'rail',route:'KL Monorail',from:'Start',to:'Medan Tuanku',direction:'Titiwangsa'},{kind:'walk',from:'Medan Tuanku',to:'Quill City Mall',minutes:5}]})''');page.add_script_tag(path=str(p/'assets/offline-viewer.js'));page.get_by_role('button',name='Open',exact=True).click();page.locator('#next').click();assert 'Exit E' in page.locator('#stationReference').inner_text();assert not errors,errors;b.close()
print('V50 mobile: USJ7 LRT/BRT transfer, BRT destination guide and offline Quill City Mall exit passed')
