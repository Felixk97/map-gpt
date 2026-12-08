"""Real iframe and parent scripts loaded via intercepted HTTPS fixture, simulated GPS."""
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(7000)
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 def route(r):
  name=urlsplit(r.request.url).path.lstrip('/')
  if name=='fixture.html':r.fulfill(content_type='text/html',body='<link rel="stylesheet" href="/assets/regional-shell.css"><main><section id="regionMapView"><button id="open">Rail</button></section></main><script>window.previews=0;document.addEventListener("map-rail-preview",e=>{previews++;e.preventDefault()})</script><script src="/assets/rail-backup.js"></script><script src="/assets/offline-rail-details.js"></script><script src="/assets/map-route-drawer.js"></script>')
  elif name=='offline-rail.html' or name.startswith('assets/') and (root/name).is_file():r.fulfill(path=str(root/name))
  else:r.abort()
 p.route('https://fixture.invalid/**',route)
 p.add_init_script('''()=>{let time=Date.now();Date.now=()=>time;window.cleared=0;Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(cb){window.fix=cb;return 7},clearWatch(){window.cleared++}}});window.sendFix=(coord)=>{time+=3000;window.fix({coords:{longitude:coord[0],latitude:coord[1],accuracy:10},timestamp:time})}}'''.replace('()=>{','(()=>{',1)+')()')
 p.goto('https://fixture.invalid/fixture.html');assert p.evaluate("MapRouteDrawer.open('#rail',document.querySelector('#open'))")
 f=p.frame_locator('iframe');f.locator('#railFrom option').first.wait_for(state='attached');frame=p.frames[-1]
 frame.evaluate('''()=>{window.line=RailBackup.lines.find(l=>l.id==='KGL');document.getElementById('railFrom').value=line.stops[5].id;document.getElementById('railTo').value=line.stops[7].id}''');f.locator('#railPlan').click();f.get_by_role('button',name='Start guidance').click();p.wait_for_function('MapRouteDrawer.isRailActive()');assert p.evaluate('previews')==1
 f.get_by_role('button',name='Enable GPS').click();f.get_by_role('button',name='I have boarded').click();p.get_by_role('button',name='Minimize').click();frame.evaluate('()=>{sendFix(line.stops[6].coord);sendFix(line.stops[6].coord)}');p.wait_for_function("document.querySelector('.rail-dock-status').textContent.includes('Approaching')");assert frame.evaluate('cleared')==0
 p.get_by_role('button',name='Expand').click();f.get_by_role('button',name='End guidance').click();p.wait_for_function('!MapRouteDrawer.isRailActive()');assert frame.evaluate('cleared')==1;assert not errors,errors
 b.close();print('PASS: actual embedded planner and parent scripts, live alert handoff, retained GPS watch, end guidance cleanup (intercepted HTTPS)')
