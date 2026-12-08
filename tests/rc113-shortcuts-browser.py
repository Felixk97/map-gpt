from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div class="app"><input id="from"><input id="to">'+str(soup.find(id='quickPlaces'))+str(soup.find(id='routeStopsEditor'))+str(soup.find(id='settingsDialog'))+'</div>')
 p.evaluate('''()=>{const place={name:'KL Sentral',coord:[101.7,3.1]},origin={name:'Maluri',coord:[101.71,3.12]},pair={origin,destination:place};let mem={'marauder.saved.v40':JSON.stringify([{...place,label:'Home'}]),'marauder.smart.v65':JSON.stringify({history:[pair],saved:[],remember:true}),'marauder-driving-language':'ms'};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]??null,setItem:(k,v)=>mem[k]=v}});window.used=[];window.active=false;window.JourneyHooks={use:v=>used.push(v.name)};window.SmartHooks={active:()=>active,setPair:(o,d)=>used.push(o.name+' → '+d.name),setDestination:v=>used.push(v.name)};window.confirm=()=>true;}''')
 for name in ['journey-tools.js','journey-tools-ui.js','smart-tools.js','smart-tools-ui.js']:p.add_script_tag(path=str(root/'assets'/name))
 # actual language controls in main dialog plus guidance-only controls outside it
 for id in ['navLanguage','tgAssistLanguage','regionRehearsalLang']:
  p.evaluate('id=>{const s=document.createElement("select");s.id=id;s.innerHTML="<option>en</option><option>ms</option><option>zh</option>";document.body.append(s)}',id)
 p.add_script_tag(path=str(root/'assets/access-display-language.js'));p.add_script_tag(content=soup.find(id='rc113-language-sync').string)
 assert p.input_value('#navLanguage')=='ms' and p.input_value('#smartLanguage')=='ms-MY';assert p.input_value('#accessDisplayLanguage')=='ms'
 p.evaluate("()=>{const e=document.querySelector('#sharedGuidanceLanguage');e.value='zh';e.dispatchEvent(new Event('change'))}")
 assert p.input_value('#smartLanguage')=='zh-CN' and p.input_value('#tgAssistLanguage')=='zh';assert p.evaluate("localStorage.getItem('marauder-driving-language')")=='zh'
 p.evaluate("()=>{const e=document.querySelector('#navLanguage');e.value='en';e.dispatchEvent(new Event('change'))}");assert p.input_value('#sharedGuidanceLanguage')=='en'
 p.locator('#quickPlaces summary').click();p.get_by_role('button',name='★ Home',exact=True).click();assert p.evaluate('used')==['KL Sentral'];assert not p.locator('#quickPlaces').evaluate('e=>e.open')
 p.locator('#quickPlaces summary').click();p.evaluate('active=true');p.get_by_role('button',name='Recent: Maluri → KL Sentral',exact=True).click();assert p.evaluate('used')==['KL Sentral'];p.evaluate('active=false');p.get_by_role('button',name='Recent: Maluri → KL Sentral',exact=True).click();assert p.evaluate('used')[-1]=='Maluri → KL Sentral'
 p.evaluate("SmartRuntime.rememberPlace({name:'Not opted in',coord:[101.73,3.1]})");assert p.locator('#quickJourneys button').count()==1
 p.evaluate("document.querySelector('#smartRememberPlaces').checked=true;document.querySelector('#smartRememberPlaces').dispatchEvent(new Event('change'))")
 p.evaluate("SmartRuntime.rememberPlace({name:'TRX',coord:[101.72,3.1]});SmartRuntime.rememberPlace({name:'TRX',coord:[101.72,3.1]})");assert p.get_by_role('button',name='Recent place: TRX',exact=True,include_hidden=True).count()==1
 p.locator('#quickPlaces summary').click();p.get_by_role('button',name='Recent place: TRX',exact=True).click();assert p.evaluate('used')[-1]=='TRX'
 p.evaluate("document.querySelector('#smartRemember').checked=false;document.querySelector('#smartRemember').dispatchEvent(new Event('change'));document.querySelector('#smartRememberPlaces').checked=false;document.querySelector('#smartRememberPlaces').dispatchEvent(new Event('change'))");assert p.locator('#quickJourneys button').count()==0; p.evaluate("SmartRuntime.rememberPlace({name:'Not saved',coord:[101.7,3.1]})");assert p.locator('#quickJourneys button').count()==0
 p.evaluate("document.querySelector('#jtForget').click()");assert p.locator('#quickPlaces').evaluate('e=>e.hidden')
 p.evaluate("document.querySelector('#settingsDialog').showModal()");p.locator('[data-settings-jump=settingsOffline]').click();assert p.evaluate('document.activeElement.id')=='settingsOffline'
 assert not errors,errors;b.close()
print('RC113 browser: linked language controls, favourite and opt-in recent shortcuts, active guidance guard, clearing data and settings category navigation passed')
