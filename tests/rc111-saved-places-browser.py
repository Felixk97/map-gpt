from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div class="app"><input id="from"><input id="to" value="Destination">'+str(soup.find(id='routeStopsEditor'))+'<dialog id="settingsDialog">'+str(soup.find(id='journeyTools'))+'</dialog></div>')
 p.evaluate('''()=>{let mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=v}});window.JourneyHooks={destination:()=>new Promise(r=>window.finishSave=r),resolve:()=>new Promise(r=>window.finishStop=r),use:()=>{}};window.confirm=()=>true;document.querySelector('dialog').showModal();document.querySelector('#journeyTools').open=true;}''')
 for name in ['journey-tools.js','journey-tools-ui.js']:p.add_script_tag(path=str(root/'assets'/name))
 p.locator('#jtLabel').fill('Home');p.locator('#jtSave').click();p.locator('#jtForget').click();p.evaluate("finishSave({name:'Destination',coord:[101.7,3]})");p.wait_for_timeout(30);assert p.locator('#jtSaved .jt-row').count()==0
 p.locator('#jtSave').click();p.evaluate("document.querySelector('#to').value='Other';document.querySelector('#to').dispatchEvent(new Event('input'));finishSave({name:'Destination',coord:[101.7,3]})");p.wait_for_timeout(30);assert p.locator('#jtSaved .jt-row').count()==0;assert 'Destination changed' in p.locator('#jtSettingsStatus').inner_text()
 p.locator('#jtSave').click();p.evaluate("finishSave({name:'Other',coord:[101.71,3]})");p.get_by_text('Home · Other',exact=True).wait_for();p.get_by_role('button',name='+ Stop',exact=True).click();assert not p.locator('#settingsDialog').is_visible();assert p.evaluate('JourneyToolsUI.stopCount()')==1;assert p.locator('#jtStops').is_visible()
 p.locator('#jtInput').fill('Stale stop');p.locator('#jtAdd').click();p.locator('#jtClear').click();p.evaluate("finishStop({name:'Stale stop',coord:[101.72,3]})");p.wait_for_timeout(30);assert p.evaluate('JourneyToolsUI.stopCount()')==0
 assert not errors,errors;b.close()
print('RC111 saved-place cancellation, destination edit protection, add-stop modal and stale stop lookup passed')
