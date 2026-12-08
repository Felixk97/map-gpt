from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
script=next(x.string for x in soup.find_all('script') if x.string and 'NavigationDraft.mount' in x.string)
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':360,'height':640});p.set_default_timeout(4000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div class="app"><div class="search"><input id="from"><input id="to"><button id="clear">Clear</button><button id="departNow">Now</button><input type="radio" name="tollMode" value="compare" checked><input type="radio" name="tollMode" value="avoid"><input type="radio" name="tollMode" value="normal"></div>'+str(soup.find(id='journeyTools'))+str(soup.find(id='routeStopsEditor'))+'</div>')
 p.evaluate('''()=>{let mem=new Map();for(const k of ['sessionStorage','localStorage'])Object.defineProperty(window,k,{value:{getItem:k=>mem.get(k)??null,setItem:(k,v)=>mem.set(k,String(v)),removeItem:k=>mem.delete(k)}});window.$=id=>document.getElementById(id);window.activeMode='drive';window.roadProfile='drive';window.driveRoutes=[{tollStatus:'avoid'}];window.chosenRoute=0;window.toCoord=[101.71,3];window.fromCoord=null;window.selectedPlaces={};window.mapReady=true;window.SmartHooks={active:()=>false};window.setMode=v=>activeMode=v;window.selectRoadProfile=v=>roadProfile=v;window.status=t=>window.message=t;window.nowClicks=0;$('departNow').onclick=()=>nowClicks++;window.JourneyHooks={context:async()=>({origin:{name:'Origin',coord:[101.7,3]},destination:{name:'Final',coord:[101.74,3]},avoid:true,excludes:[]}),request:async(a,b)=>[{geometry:{type:'LineString',coordinates:[a,b]},distance:1000,duration:60,tollStatus:'avoid'}],activate:async(a,b)=>{toCoord=b.coord;$('to').value=b.name},isCurrentStop:p=>JSON.stringify(toCoord)===JSON.stringify(p.coord)};}''')
 for f in ['journey-tools','journey-tools-ui','navigation-recovery']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 p.add_script_tag(content="const status=t=>window.message=t;");p.add_script_tag(content=script)
 p.evaluate("JourneyToolsUI.restoreStops([{name:'A',coord:[101.71,3]},{name:'B',coord:[101.72,3]}]);JourneyToolsUI.calculateFromSearch()")
 p.get_by_text('Load first leg',exact=True).click();p.get_by_text('Confirm stop reached & load next leg').wait_for();assert p.evaluate('JourneyToolsUI.recoveryDraft().stops.map(x=>x.name)')==['A','B']
 p.once('dialog',lambda d:d.accept());p.get_by_text('Confirm stop reached & load next leg').click();assert p.evaluate('JourneyToolsUI.recoveryDraft().stops.map(x=>x.name)')==['B']
 p.evaluate("NavigationRecovery.capture();$('from').value='';$('to').value='';NavigationRecovery.offer()")
 assert p.get_by_text('Interrupted multi-stop journey').is_visible();p.get_by_role('button',name='Restore journey').click();assert p.locator('#to').input_value()=='Final';assert p.locator('#from').input_value()=='My location';assert p.evaluate('JourneyToolsUI.stopCount()')==1;assert p.evaluate('fromCoord===null')
 p.evaluate("NavigationDraft.save(sessionStorage,{mode:'rail',name:'Universiti',coord:[101.66,3.11],preference:'compare'});$('from').value='';$('to').value='';NavigationRecovery.offer()")
 assert p.get_by_text('Interrupted public transport journey').is_visible();p.get_by_role('button',name='Restore journey').click();assert p.evaluate('activeMode')=='rail';assert p.evaluate('nowClicks')==1;assert p.locator('#to').input_value()=='Universiti';assert p.evaluate('fromCoord===null');assert not errors,errors
 b.close()
print('RC110 ordered remaining stops and explicit public transport destination restore passed')
