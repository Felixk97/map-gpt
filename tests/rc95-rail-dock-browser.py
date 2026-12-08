"""Parent rail dock integration with a simulated same-origin frame and station data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<base href="https://fixture.invalid/app/"><main><section id="regionMapView"><button id="open">Rail</button><button id="road">Drive</button><canvas width="300" height="300"></canvas></section></main>')
 p.add_style_tag(path=str(root/'assets/regional-shell.css'))
 p.evaluate('''()=>{window.previews=0;window.road=0;document.querySelector('#road').onclick=()=>window.road++;window.OfflineRailDetails={validatePreview:j=>j?.legs?.length?j:null};document.addEventListener('map-rail-preview',e=>{previews++;e.preventDefault()});}''')
 p.add_script_tag(path=str(root/'assets/map-route-drawer.js'));assert p.evaluate("MapRouteDrawer.open('#rail',document.querySelector('#open'))")
 p.evaluate('''()=>{const f=document.querySelector('iframe');f.removeAttribute('src');f.srcdoc='<p>Rail guide fixture</p>';window.original=f;window.send=(active,summary,origin=location.origin,source=f.contentWindow)=>window.dispatchEvent(new MessageEvent('message',{source,origin,data:{type:'marauder-rail-guide-status',active,summary,journey:{legs:[{}]}}}));}''')
 p.evaluate("send(true,'Untrusted','https://other.invalid')");assert not p.evaluate('MapRouteDrawer.isRailActive()')
 p.evaluate("send(true,'Boarding · Usual platform 1')");assert p.evaluate('MapRouteDrawer.isRailActive()');assert p.evaluate('previews')==1
 p.get_by_role('button',name='Minimize').click();assert p.locator('.rail-docked').is_visible();assert 'Boarding' in p.locator('.rail-dock-status').inner_text();assert p.evaluate("original===document.querySelector('iframe')")
 p.evaluate("send(true,'Approaching Universiti · Prepare to get off')");assert 'Approaching Universiti' in p.locator('.rail-dock-status').inner_text();assert p.evaluate('previews')==1
 p.evaluate("document.querySelector('#road').click()");assert p.evaluate('road')==0;assert not p.locator('.rail-docked').count();assert not p.evaluate("MapRouteDrawer.open('#parking')");assert not p.evaluate('MapRouteDrawer.close()')
 p.get_by_role('button',name='Minimize').click();p.get_by_role('button',name='Expand').click();assert p.evaluate("original===document.querySelector('iframe')")
 p.evaluate("send(false,'Journey guidance')");assert not p.evaluate('MapRouteDrawer.isRailActive()');assert p.evaluate('MapRouteDrawer.close()');p.wait_for_function("!document.querySelector('dialog')");p.evaluate("document.querySelector('#road').click()");assert p.evaluate('road')==1;assert not errors,errors
 b.close();print('PASS: live dock status, same iframe retained, untrusted message rejected, conflicting actions blocked, clean close')
