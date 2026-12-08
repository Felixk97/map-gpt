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
 p.evaluate('''()=>{const leg={kind:'rail',route:'Fixture MRT',from:'Origin',to:'Final',stopCoords:[[101.7,3.1],[101.702,3.1]],stops:['Origin','Final']};window.j={legs:[leg]};window.captured=null;window.NavigationRecovery={capture(){captured=TransitGuide.recoveryDraft()}};TransitGuide.attach(j,document.querySelector('#results'),()=>{},null,{recoveryDestination:{name:'Final',coord:[101.702,3.1]}});}''')
 p.get_by_text('Start journey & GPS reminders',exact=True).click();p.evaluate('emit(101.7);clock+=16000');p.wait_for_function("document.querySelector('#tgLocation').textContent.includes('outdated')");p.evaluate('emit(101.7);emit(101.7,5,-1000)');assert 'GPS ±5' in p.locator('#tgLocation').inner_text();p.evaluate('window.dispatchEvent(new Event("pagehide"))');assert p.evaluate('captured')=={'mode':'rail','name':'Final','coord':[101.702,3.1],'preference':'compare'};p.locator('#tgStop').click();assert p.evaluate('TransitGuide.recoveryDraft()') is None;assert not errors,errors;b.close()
print('RC110 transit GPS expiry, out-of-order fix protection and actual session draft capture passed')
