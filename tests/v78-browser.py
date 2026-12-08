from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']); p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div id="comfort"></div>')
 for f in ['nawira.js','route-places.js','walk-comfort.js','walk-comfort-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const a=[101.699,3.1],b=[101.7,3.1],c=[101.701,3.1],u=[101.699,3.1005],v=[101.701,3.1005];const routes=[{coordinates:[a,b,c],distance:.222,minutes:4},{coordinates:[a,u,v,c],distance:.333,minutes:6}];const way=(points,tags)=>({geometry:points.map(([lon,lat])=>({lon,lat})),tags});window.fetch=async()=>({ok:true,json:async()=>({elements:[way(routes[0].coordinates,{covered:'no',lit:'no'}),way(routes[1].coordinates,{covered:'yes',lit:'yes'})]})});window.selected=null;WalkComfortUI.render(document.getElementById('comfort'),{routeGeometry:routes[0].coordinates,routedDistance:.222,routedMinutes:4,walkSteps:[]},{alternatives:async()=>routes,chooseAlternative:(r,p)=>{window.selected={r,p}}});}''')
 p.get_by_role('button',name='Compare online routes for shelter').click();p.get_by_text('Ranked by mapped shelter preference',exact=False).wait_for();assert p.locator('#comfort .card strong').first.inner_text().startswith('Alternative 1');p.get_by_role('button',name='Use this walking route').click();assert p.evaluate('selected.p')=='shelter'
 p.get_by_role('button',name='Compare online routes for lighting').click();p.get_by_text('Ranked by mapped lighting preference',exact=False).wait_for();p.get_by_role('button',name='Use this walking route').click();assert p.evaluate('selected.p')=='lighting';assert not errors,errors;b.close()
print('V78 mobile online walking comfort comparison and explicit selection passed')
