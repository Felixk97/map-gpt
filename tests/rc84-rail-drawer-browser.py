"""Map sheet and route message simulation, with no real-origin claims."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000)
 p.set_content('<base href="https://fixture.invalid/app/"><main><section id="regionMapView"><button id="open">Saved routes</button></section></main>')
 p.add_style_tag(path=str(root/'assets/regional-shell.css'))
 p.evaluate('''()=>{Object.defineProperty(window,'localStorage',{value:{}});window.OfflineNav={read:()=>[{id:'route1'}]};window.SmartHooks={active:()=>false};window.selected=[];document.addEventListener('map-route-select',e=>{selected.push(e.detail.id);e.preventDefault()});}''')
 p.add_script_tag(path=str(root/'assets/map-route-drawer.js'))
 assert p.evaluate("MapRouteDrawer.open('',document.getElementById('open'))")
 assert p.locator('dialog').is_visible();assert 'embedded=1&map=1' in p.locator('iframe').get_attribute('src')
 p.evaluate('''()=>{const f=document.querySelector('iframe');f.removeAttribute('src');f.srcdoc='<p>Simulated local route library</p>'}''')
 p.evaluate('''()=>window.dispatchEvent(new MessageEvent('message',{source:window,origin:location.origin,data:{type:'marauder-show-saved-route',id:'route1'}}))''');assert p.evaluate('selected.length')==0
 p.evaluate('''()=>window.dispatchEvent(new MessageEvent('message',{source:document.querySelector('iframe').contentWindow,origin:'https://untrusted.invalid',data:{type:'marauder-show-saved-route',id:'route1'}}))''');assert p.evaluate('selected.length')==0
 p.evaluate('''()=>window.dispatchEvent(new MessageEvent('message',{source:document.querySelector('iframe').contentWindow,origin:location.origin,data:{type:'marauder-show-saved-route',id:'unknown'}}))''');assert p.evaluate('selected.length')==0
 p.evaluate('''()=>window.dispatchEvent(new MessageEvent('message',{source:document.querySelector('iframe').contentWindow,origin:location.origin,data:{type:'marauder-show-saved-route',id:'route1'}}))''');p.wait_for_function("!document.querySelector('dialog')");assert p.evaluate('selected')==['route1']
 p.evaluate('''()=>document.addEventListener('map-route-before-open',e=>e.preventDefault(),{once:true})''');assert not p.evaluate("MapRouteDrawer.open('#parking')")
 assert p.evaluate("MapRouteDrawer.open('#parking')");assert '#parking' in p.locator('iframe').get_attribute('src');p.get_by_role('button',name='Close saved routes').click();p.wait_for_function("!document.querySelector('dialog')")
 assert p.evaluate("MapRouteDrawer.open('#rail')");assert 'offline-rail.html?embedded=1&map=1' in p.locator('iframe').get_attribute('src');assert p.get_by_text('Rail planner',exact=True).is_visible();p.get_by_role('button',name='Stations',exact=True).click();assert 'stations.html?embedded=1&map=1' in p.locator('dialog[open] iframe').get_attribute('src');p.get_by_role('button',name='Rail planner',exact=True).click();assert 'offline-rail.html?embedded=1&map=1' in p.locator('dialog[open] iframe').get_attribute('src');p.get_by_role('button',name='Close rail planner').click();p.wait_for_function("!document.querySelector('dialog')")
 b.close();print('PASS: map sheet, parking URL, close, active GPS guard, invalid message rejection, valid route handoff (simulated frame)')
