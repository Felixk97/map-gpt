"""Execute the real staged Locate implementation with a synthetic map adapter."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
html=(root/'android/app/build/generated/offlineAssets/workspace/home/index.html').read_text()
start=html.index('let androidLocateMarker=null;async function locate()')
end=html.index('\n',start)
locate=html[start:end]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 page=b.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<input id="from" value="Manual origin"><input id="to" value="Destination"><p id="status"></p>')
 page.evaluate("""()=>{window.$=id=>document.getElementById(id);window.locationEpoch=0;window.routeEpoch=0;window.activeMode='drive';window.userPos=null;window.fromCoord=[101.7,3.1];window.selectedPlaces={from:{name:'Manual origin'}};window.routeAbort=new AbortController();window.lastFit=[1];window.driveRoutes=[{id:1}];window.hasTransitJourney=false;window.mapReady=true;window.markers=[];window.removed=0;window.map={flyTo(o){window.centre=o.center},getPitch(){return 0}};window.addMarker=(coord)=>{const m={coord,remove(){removed++}};markers.push(m);return m};window.closeAllAutocomplete=()=>{};window.SmartHooks={active:()=>false};window.nextFix={coord:[101.72,3.11],accuracy:8};window.AndroidMapHome={acquireLocateFix:async()=>nextFix,gpsNotice:s=>window.notice=s};}""")
 page.add_script_tag(content="function status(s){document.getElementById('status').textContent=s;}\n"+locate)
 page.evaluate('locate()')
 assert page.evaluate("$('from').value==='Manual origin'&&fromCoord[0]===101.7&&driveRoutes[0].id===1&&centre[0]===101.72&&notice.includes('route retained')&&markers.length===1")
 page.evaluate('nextFix={coord:[101.73,3.11],accuracy:7};locate()')
 assert page.evaluate('markers.length===1&&removed===1&&centre[0]===101.73')
 page.evaluate('routeAbort=null;lastFit=null;driveRoutes=[];locate()')
 assert page.evaluate("$('from').value==='My location'&&fromCoord[0]===101.73&&markers.length===1&&removed===2")
 assert not errors,errors
 b.close()
print('PASS: staged Locate preserves existing journey and replaces only its own marker; no-route GPS origin still works')
