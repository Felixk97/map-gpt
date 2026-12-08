from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<meta name="viewport" content="width=device-width, initial-scale=1">'+str(soup.find(id='transitGuide'))+'<div id="results"></div>');p.add_style_tag(path=str(root/'assets/transit-guide.css'))
 p.evaluate('''()=>{const mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]||null,setItem:(k,v)=>mem[k]=v}});window.clock=Date.now();Date.now=()=>clock;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 5},clearWatch(){}}});window.emit=(lon,accuracy=5,dt=3000)=>{clock+=dt;fix({timestamp:clock,coords:{longitude:lon,latitude:3.1,accuracy}})};}''')
 for f in ['lanes','transit-guide','transit-guide-ui']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.evaluate('''()=>{clock=Date.parse('2026-12-06T15:55:00Z');const t=TransitGuideCore.nowMYT(clock);const leg={kind:'rail',route:'Fixture MRT',from:'Origin',to:'Final',departure:t+600,arrival:t+1200,stopCoords:[[101.7,3.1],[101.702,3.1]],stops:['Origin','Final']};TransitGuide.attach({legs:[leg]},document.querySelector('#results'),()=>{},null);}''')
 p.get_by_text('Start journey & GPS reminders',exact=True).click();assert '2026-12-07 · 00:05 MYT' in p.locator('#tgTime').inner_text();assert 'Published schedule' in p.locator('#tgTime').inner_text();p.evaluate('clock+=660000');p.wait_for_function("document.querySelector('#tgTime').textContent.includes('Departure time passed')",timeout=16000);assert '00:05 MYT' in p.locator('#tgTime').inner_text();assert '2026-12-07' not in p.locator('#tgTime').inner_text();assert not errors,errors;b.close()
print('RC112 transit midnight service date and expired departure display passed')
