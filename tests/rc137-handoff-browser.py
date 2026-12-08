"""Exercise the real web handoff button block without launching a phone app."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
s=(root/'index.html').read_text();start=s.index('if(window.AndroidHandoff?.eligible(');end=s.index('out.append(offlineRouteSaveButton(',start);block=s[start:end]
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page();p.set_content('<div class="app"><div id="out"></div></div>');p.add_script_tag(path=str(root/'assets/android-handoff.js'))
    p.add_script_tag(content='''(()=>{const out=document.querySelector('#out'),navigator={userAgent:'Android',onLine:true},location={href:''},d={coord:[101.6863,3.134]},driveRoutes=[{}];let chosenRoute=0,routeEpoch=0;window.approve=false;window.confirmations=0;window.message='';const status=x=>window.message=x;const confirm=()=>{window.confirmations++;return window.approve};window.JourneyToolsUI={hasStops:()=>false};window.addNative=()=>{out.replaceChildren();'''+block+'''};window.readIntent=()=>location.href;window.invalidate=()=>routeEpoch++;window.offline=()=>navigator.onLine=false;})();''')
    p.evaluate('addNative()');button=p.get_by_role('button',name='Open Android navigation');assert button.count()==1
    button.click();assert p.evaluate('confirmations')==1 and p.evaluate('readIntent()')==''
    p.evaluate('approve=true');button.click();assert p.evaluate('readIntent()')=='intent://drive/?lat=3.134000&lon=101.686300#Intent;scheme=maraudersmap;package=com.maraudersmap.navigation;end'
    p.evaluate('invalidate()');button.click();assert p.evaluate('confirmations')==2 and 'new online' in p.evaluate('message')
    p.evaluate('offline();addNative()');assert button.count()==0
    b.close()
print('PASS: Android route handoff button; cancellation, explicit consent, stale route and offline guards (mock app launch).')
