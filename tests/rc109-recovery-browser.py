from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
script=next(x.string for x in soup.find_all('script') if x.string and 'NavigationDraft.mount' in x.string)
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<html><body><div class="search"><input id="from"><input id="to"><button id="clear">Clear</button><input type="radio" name="tollMode" value="compare" checked><input type="radio" name="tollMode" value="avoid"></div></body></html>')
 p.evaluate("""()=>{const m=new Map();Object.defineProperty(window,'sessionStorage',{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}})}""");p.add_script_tag(path=str(root/'assets/navigation-recovery.js'))
 p.evaluate('''()=>{window.$=id=>document.getElementById(id);window.activeMode='drive';window.roadProfile='drive';window.driveRoutes=[{tollStatus:'avoid'}];window.chosenRoute=0;window.toCoord=[101.686,3.135];window.fromCoord=[101.7,3.1];window.selectedPlaces={};window.mapReady=true;window.SmartHooks={active:()=>false};window.JourneyToolsUI={hasStops:()=>false};window.setMode=v=>activeMode=v;window.selectRoadProfile=v=>roadProfile=v;$('to').value='KL Sentral';}''')
 p.add_script_tag(content='const status=t=>window.message=t;');p.add_script_tag(content=script);p.evaluate('NavigationRecovery.capture()');assert p.evaluate("JSON.parse(sessionStorage.getItem(NavigationDraft.KEY)).preference")=='avoid'
 p.evaluate("$('from').value='';$('to').value='';NavigationRecovery.offer()")
 assert p.get_by_text('Interrupted driving session').is_visible();assert p.locator('#from').input_value()==''
 p.evaluate('mapReady=false');p.get_by_role('button',name='Restore destination').click();assert p.get_by_text('Interrupted driving session').is_visible();assert p.locator('#from').input_value()==''
 p.evaluate('mapReady=true');p.get_by_role('button',name='Restore destination').click();assert p.locator('#from').input_value()=='My location';assert p.locator('#to').input_value()=='KL Sentral';assert p.locator('input[value=avoid]').is_checked();assert p.evaluate('fromCoord===null');assert p.evaluate('sessionStorage.getItem(NavigationDraft.KEY)===null');assert not p.get_by_text('Interrupted driving session').is_visible()
 p.evaluate("NavigationRecovery.capture();$('from').value='';$('to').value='';NavigationRecovery.offer()")
 p.locator('#to').fill('Different destination');assert not p.get_by_text('Interrupted driving session').is_visible();assert p.evaluate('sessionStorage.getItem(NavigationDraft.KEY)===null');assert not errors,errors
 print('RC109: actual destination recovery UI, blocked map, explicit restore, toll choice, fresh-origin placeholder, draft discard passed');b.close()
