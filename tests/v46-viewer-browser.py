from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':360,'height':640});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(re.sub(r'<script.*?</script>','',(p/'offline.html').read_text(),flags=re.S));page.evaluate('''()=>{let raw={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>raw[k]||null,setItem:(k,v)=>raw[k]=v}})}''')
 for f in ['transit-guide.js','offline-journey.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>OfflineJourney.save(localStorage,{legs:[{kind:'rail',route:'MRT',from:'Alpha',to:'Beta',direction:'North',boardingPlatform:'2',alightingPlatform:'1',stops:['Alpha','Beta'],stopCoords:[[101,3],[101.01,3]]}]})''');page.add_script_tag(path=str(p/'assets/offline-viewer.js'));page.get_by_role('button',name='Open',exact=True).click();assert page.locator('#platform').inner_text()=='Platform 2';assert page.locator('#routeDiagram svg polyline').count()==1;assert page.locator('#next').is_enabled();page.locator('#next').click();assert 'Arrival platform/bay 1' in page.locator('#timing').inner_text();page.get_by_role('button',name='Delete').click();assert 'No saved journeys' in page.locator('#state').inner_text();assert not errors,errors;b.close();print('V45 isolated offline viewer, simulated storage, Next-only boarding, arrival platform and deletion passed')
