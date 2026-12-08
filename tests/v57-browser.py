from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<main id="results"></main>');page.evaluate('''()=>{let db={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>db[k]||null,setItem:(k,v)=>db[k]=v}})}''')
 for f in ['access-journey.js','access-journey-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>AccessJourneyUI.render({legs:[{kind:'rail',route:'MRT Kajang Line',from:'A',to:'B',direction:'Kajang',boardingPlatform:'2'}]},document.getElementById('results'))''');page.get_by_text('Step-free journey checks & assistance',exact=True).click();page.get_by_text('Mark lift problem',exact=True).click();assert 'Potential barriers: 1' in page.locator('main').inner_text();assert page.locator('a[href="tel:+60378852585"]').count()==1;page.get_by_text('Clear selected lift report').click();assert 'No known barrier' in page.locator('main').inner_text();page.get_by_text('Prepare journey to share').click();assert 'Published boarding platform/bay 2' in page.locator('textarea').input_value();assert not errors,errors;b.close()
print('V57 simulated phone: local lift report, clearing, operator assistance and itinerary sharing preview passed')
