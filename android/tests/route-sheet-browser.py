"""Exercise the actual Android home presentation controller in Chromium, without a map renderer.
The map adapter is a geometry-only fixture. Full MapLibre tests remain separate.
"""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
js=(root/'android/workspace/android-map-home.js').read_text()
css=(root/'android/workspace/android-map-home.css').read_text()
html='''<!doctype html><html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0} .app{height:100dvh;display:grid;grid-template-rows:70% 30%;overflow:hidden}.sidebar{overflow-y:auto;grid-row:2;min-height:0}.map-wrap{grid-row:1;min-height:0;background:#ecf4f6;position:relative}.sheet-handle{position:sticky;top:0;z-index:1;background:white}.brand{height:32px}.search{height:100px}.content{min-height:900px} #routeResults{height:700px} #railRouteResults{height:700px} #sheetSize{height:32px;width:100%}.map-view-btn{position:absolute;right:4px;bottom:4px} input{display:block;width:95%;font-size:16px;height:40px}
</style></head><body><p id="androidConnection" hidden></p><main class="app"><div class="map-wrap"><button id="mapViewBtn" class="map-view-btn">Expand map</button><button id="locate">Locate</button></div><aside class="sidebar"><div class="sheet-handle"><button id="sheetSize" aria-pressed="false"><span>Expand journey details</span></button></div><div class="brand">Map</div><div class="search"><input id="from"><input id="to"><button id="routeBtn">Find route</button></div><div class="content"><div style="height:220px">Options</div><div id="routeResults">Results</div><div id="railRouteResults" hidden></div></div></aside></main><button id="androidGpsStart" hidden></button><div id="mapRetry" hidden></div></body></html>'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content(html);page.add_style_tag(content=css)
 page.evaluate('''()=>{window.routeEpoch=0;window.activeMode='drive';window.locationEpoch=0;window.mapReady=true;window.lastFit=null;window.syncAndroidMapResize=()=>{};window.fitLines=()=>{};window.SmartHooks={active:()=>false};const a=document.querySelector('.app');document.getElementById('sheetSize').onclick=()=>a.classList.toggle('details-expanded');document.getElementById('mapViewBtn').onclick=()=>a.classList.toggle('map-expanded');}''')
 page.add_script_tag(content=js)
 show="AndroidMapHome.showRouteResults(document.getElementById('routeResults'))"
 expanded="document.querySelector('.app').classList.contains('details-expanded')"
 scroll="document.querySelector('.sidebar').scrollTop"
 page.evaluate(show);page.wait_for_function(expanded);page.wait_for_function(scroll+'>0')
 page.locator('#sheetSize').click();page.evaluate(show);page.wait_for_timeout(100);assert not page.evaluate(expanded)
 page.evaluate('routeEpoch++;'+show);page.wait_for_function(expanded);page.wait_for_function(scroll+'>0')
 page.locator('.sidebar').dispatch_event('wheel',{'deltaY':100});page.evaluate('document.querySelector(".sidebar").scrollTop=40;'+show);page.wait_for_timeout(100);assert page.evaluate(scroll)==40
 page.locator('#mapViewBtn').click();page.evaluate(show);page.wait_for_timeout(100);assert page.evaluate("document.querySelector('.app').classList.contains('map-expanded')")
 # New search may open the route sheet again; a subsequent result must not dismiss a newly focused field.
 page.evaluate('routeEpoch++;'+show);page.wait_for_function(expanded);page.locator('#to').focus();page.wait_for_function("document.querySelector('.app').classList.contains('android-search-focus')")
 page.set_viewport_size({'width':390,'height':410});page.evaluate(show)
 assert page.evaluate("document.activeElement.id==='to'")
 page.wait_for_function("document.getElementById('to').getBoundingClientRect().bottom<=410")
 # Android Back first dismisses editing, then closes the detail sheet, without ending the app.
 assert page.evaluate('AndroidMapHome.handleBack()') is True
 assert page.evaluate("document.activeElement.id!=='to'&&!document.querySelector('.app').classList.contains('android-search-focus')")
 assert page.evaluate('AndroidMapHome.handleBack()') is True
 assert not page.evaluate(expanded)
 assert page.evaluate('AndroidMapHome.handleBack()') is False
 page.evaluate(show);page.wait_for_timeout(80);assert not page.evaluate(expanded)
 # Back cannot silently stop guidance.
 page.evaluate('SmartHooks.active=()=>true');assert page.evaluate('AndroidMapHome.handleBack()') is False
 page.evaluate('SmartHooks.active=()=>false')
 # Check keyboard-height layout and suggestion geometry in a short viewport.
 page.evaluate("""()=>{const t=document.getElementById('to'),wrap=document.createElement('div');wrap.className='autocomplete-wrap';t.before(wrap);wrap.append(t);const suggestions=document.createElement('div');suggestions.className='suggestions show';suggestions.id='toSuggestions';suggestions.innerHTML='<div class="suggestion">Destination A</div><div class="suggestion">Destination B</div>';wrap.append(suggestions);} """)
 page.add_style_tag(content='.suggestions{position:absolute;top:100%;max-height:145px}.autocomplete-wrap{position:relative}.search{height:auto}')
 page.set_viewport_size({'width':390,'height':340});page.locator('#to').focus()
 page.wait_for_function("document.querySelector('.app').classList.contains('android-search-focus')")
 page.wait_for_function("document.querySelector('.map-wrap').getBoundingClientRect().height<1")
 assert page.evaluate("(()=>{const s=document.getElementById('toSuggestions'),r=s.getBoundingClientRect(),t=document.getElementById('to').getBoundingClientRect();return getComputedStyle(s).position==='relative'&&r.top>=t.bottom&&r.height>0&&r.bottom<=340})()")
 # A route that completes while editing is presented after the field loses focus.
 page.evaluate('AndroidMapHome.handleBack();routeEpoch++;document.querySelector(".app").classList.remove("details-expanded");document.getElementById("to").focus();'+show)
 assert not page.evaluate(expanded)
 page.locator('#to').blur();page.wait_for_function(expanded)
 assert not errors,errors
 # Respect a map expansion while the first result of the new route is still pending.
 page.set_viewport_size({'width':390,'height':844})
 page.evaluate('AndroidMapHome.handleBack();routeEpoch++')
 page.locator('#mapViewBtn').click()
 assert page.evaluate("document.querySelector('.app').classList.contains('map-expanded')")
 page.evaluate(show)
 assert page.evaluate("document.querySelector('.app').classList.contains('map-expanded')"), 'first late result overrode manual map expansion'
 page.evaluate('routeEpoch++;'+show)
 page.wait_for_function(expanded)
 # Compact landscape uses a side-by-side map/sheet layout on a touch device.
 land=b.new_page(viewport={'width':844,'height':390},has_touch=True)
 land_errors=[];land.on('pageerror',lambda e:land_errors.append(str(e)))
 land.set_content(html);land.add_style_tag(content=css)
 land.evaluate('''()=>{window.routeEpoch=0;window.activeMode='rail';window.locationEpoch=0;window.mapReady=false;window.hasTransitJourney=true;window.lastFit=null;window.SmartHooks={active:()=>false};window.syncAndroidMapResize=()=>{};window.fitLines=()=>{};for(const id of ['mapAvailabilityTitle','mapAvailabilityText','androidLocationNotice','androidGpsStatus']){const p=document.createElement('p');p.id=id;document.body.append(p);}document.getElementById('mapRetry').hidden=false;}''')
 land.add_script_tag(content=js)
 assert land.evaluate("(()=>{const m=document.querySelector('.map-wrap').getBoundingClientRect(),s=document.querySelector('.sidebar').getBoundingClientRect();return m.width>300&&s.width>=250&&m.right<=s.left+1&&Math.abs(m.top-s.top)<2})()")
 # A failed map with an existing rail preview must not reload on reconnection.
 land.evaluate('window.railSentinel=179;AndroidMapHome.connection(false);AndroidMapHome.connection(true)')
 land.wait_for_timeout(1000);assert land.evaluate('window.railSentinel')==179
 # A vendor GPS exception is contained rather than breaking the app event handler.
 land.evaluate("AndroidMapHome.connection(false);Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(){throw Error('GPS unavailable')},clearWatch(){}}});document.getElementById('locate').click();")
 assert land.evaluate("document.getElementById('androidLocationNotice').textContent.includes('GPS unavailable')")
 # A delayed offline fix must not pull the camera away from a different journey.
 land.evaluate("""()=>{mapReady=true;window.gpsCallbacks=[];window.gpsCleared=[];window.centres=[];window.map={easeTo:o=>centres.push(o.center)};window.maplibregl={Marker:class{constructor(){this.el=document.createElement('div')}setLngLat(p){this.coord=p;return this}addTo(){return this}getElement(){return this.el}remove(){}}};Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(ok,err){gpsCallbacks.push({ok,err});return gpsCallbacks.length},clearWatch(id){gpsCleared.push(id)}}});document.getElementById('locate').click();routeEpoch++;gpsCallbacks.at(-1).ok({timestamp:Date.now(),coords:{latitude:3.1,longitude:101.7,accuracy:8}})}""")
 assert land.evaluate('!!window.__androidGpsMarker&&centres.length===0')
 land.evaluate("document.getElementById('locate').click()")
 assert land.evaluate('centres.length===1')
 # Pausing clears the old marker/watch and its delayed callbacks cannot recenter the next session.
 land.evaluate("AndroidMapHome.pause();AndroidMapHome.resume();gpsCallbacks.at(0).ok({timestamp:Date.now()+1,coords:{latitude:3.2,longitude:101.8,accuracy:8}})")
 assert land.evaluate('gpsCleared.includes(1)&&gpsCallbacks.length===2&&centres.length===1&&!window.__androidGpsMarker')
 land.evaluate("gpsCallbacks.at(-1).ok({timestamp:Date.now()+2,coords:{latitude:3.11,longitude:101.71,accuracy:8}})")
 assert land.evaluate('!!window.__androidGpsMarker&&centres.length===1')
 assert not land_errors,land_errors
 b.close()
print('PASS: automatic route sheet, manual collapse, user scrolling, map expansion, and keyboard focus retention (Chromium geometry fixture)')
