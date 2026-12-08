from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True);p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<div id="comfort"></div>')
 for f in ['nawira.js','route-places.js','walk-comfort.js','walk-comfort-ui.js']:p.add_script_tag(path=str(root/'assets'/f))
 p.evaluate('''()=>{const a=[101.699,3.1],b=[101.7,3.1],c=[101.701,3.1];const routes=[{coordinates:[a,b,c],distance:.222,minutes:4}];window.fetch=async()=>({ok:true,json:async()=>({elements:[]})});window.selected=null;WalkComfortUI.render(document.getElementById('comfort'),{routeGeometry:routes[0].coordinates,routedDistance:.222,routedMinutes:4,walkSteps:[]},{alternatives:async()=>routes,chooseAlternative:(r,p)=>{window.selected={r,p}}});}''')
 p.get_by_role('button',name='Compare online routes for lighting').click();p.get_by_role('button',name='Keep current route and preference').click();assert p.evaluate('selected.p')=='lighting';assert not errors,errors;b.close()
print('V79 phone UI: keep current route and reapply selected comfort preference passed')
