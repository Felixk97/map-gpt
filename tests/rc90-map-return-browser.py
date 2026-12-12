from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':900,'height':800});p.set_default_timeout(8000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.route('**/*',lambda route:route.abort())
 section=p.evaluate("""html=>new DOMParser().parseFromString(html,'text/html').getElementById('offlineMainMap').outerHTML""",(root/'index.html').read_text())
 p.set_content('<html><head><style>canvas{width:100%;height:350px}</style></head><body><div id="onlineMap">Original online map and route remain here</div>'+section+'</body></html>')
 for js in ['offline-area','region-pack','shared-map-store','regional-view','offline-main-map']:p.add_script_tag(path=str(root/'assets'/f'{js}.js'))
 p.evaluate('''()=>{const chunk={id:'one',center:[101.7,3.1],size:2000,name:'Fixture section',mapDetailVersion:2};const pack={name:'Renamed fixture area',sourceDate:'2026-11-30',chunks:[chunk]};const item={pack,chunks:[chunk],read:async()=>({box:RegionalView.bounds(chunk),features:[{kind:'road',subtype:'residential',label:'Fixture Street',points:[[101.695,3.1],[101.705,3.1]]}]})};window.online=true;window.ready=true;window.probeOK=true;window.pos=[101.7,3.1];window.route={points:[[101.695,3.1],[101.705,3.1]]};window.probes=0;window.navigationActive=false;window.deferredCount=0;window.tick=null;window.integration=OfflineMainMap.mount({host:document.querySelector('#offlineMainMap'),viewerElement:document.querySelector('#regionMapView'),library:{list:async()=>[item]},V:RegionalView,getCenter:()=>pos,getRoute:()=>route,onlineReady:()=>ready,isOnline:()=>online,probe:async()=>{probes++;return probeOK},onRetry:()=>{},onReturn:v=>window.returnedView=v,canOpen:()=>!navigationActive,onDeferred:()=>deferredCount++,interval:f=>{tick=f;return 1},clearIntervalFn:()=>{}});}''')
 p.evaluate("online=false;dispatchEvent(new Event('offline'))")
 p.wait_for_function("integration.state().hasViewer && document.querySelector('#regionMapStatus').textContent.includes('1 sections visible')")
 assert p.locator('#regionMapTitle').inner_text()=='Renamed fixture area';assert p.locator('#regionSavedRoute').input_value()=='current';assert p.locator('#region3D').get_attribute('aria-pressed')=='false';assert p.evaluate('probes')==0
 p.locator('#regionQuery').fill('Fixture Street');p.locator('#regionFind').click();p.wait_for_function("document.querySelector('#regionSearchStatus').textContent.includes(' result')")
 p.evaluate("online=true;probeOK=false;dispatchEvent(new Event('online'))");p.wait_for_function("document.querySelector('#fallbackStatus').textContent.includes('service unavailable')");assert p.evaluate('integration.state().active')
 p.evaluate("probeOK=true;dispatchEvent(new Event('online'))");p.wait_for_function('!integration.state().active');assert p.locator('#offlineMainMap').is_hidden();assert p.locator('#onlineMap').is_visible();assert p.evaluate('route.points.length')==2
 p.evaluate('integration.openDownloaded()');p.wait_for_function('integration.state().hasViewer && integration.state().manual');p.evaluate("dispatchEvent(new Event('online'));dispatchEvent(new Event('marauder-map-ready'));for(let i=0;i<13;i++)tick()")
 assert p.evaluate('integration.state().hasViewer');assert p.evaluate('integration.state().manual')
 p.locator('#regionalSavedTools summary').click()
 p.locator('#regionSavedRoute').select_option('');p.evaluate('route={points:[[101.695,3.1],[101.706,3.1]]};tick()');assert p.locator('#regionSavedRoute').input_value()==''
 p.locator('#regionSavedRoute').select_option('current');p.evaluate('route=null;tick()');assert p.locator('#regionSavedRoute').input_value()==''
 p.locator('#regionMapClose').click();assert not p.evaluate('integration.state().active')
 p.evaluate("navigationActive=true;online=false;dispatchEvent(new Event('offline'))");assert p.evaluate('deferredCount')==1;assert not p.evaluate('integration.state().active');p.evaluate('navigationActive=false;tick()');p.wait_for_function('integration.state().hasViewer');p.evaluate("online=true;dispatchEvent(new Event('online'))");p.wait_for_function('!integration.state().active')
 # Connection recovery must not interrupt active offline GPS; return camera only after safe stop.
 p.evaluate("""()=>{
   window.gpsMode='throw';window.gpsCleared=[];window.gpsCallbacks=[];
   Object.defineProperty(navigator,'geolocation',{configurable:true,value:{
     watchPosition(ok,fail){
       gpsCallbacks.push({ok,fail});
       if(gpsMode==='throw')throw Error('Synthetic location registration error');
       if(gpsMode==='deny'){fail({code:1});return 23;}
       return 42;
     },
     clearWatch(id){gpsCleared.push(id);}
   }});online=false;dispatchEvent(new Event('offline'));
 }""")
 p.wait_for_function('integration.state().hasViewer')
 track=p.locator('#regionTrackGPS')
 track.click()
 assert track.inner_text()=='Start GPS' and not errors, ('provider exception left GPS stopped only visually',errors)
 assert 'unavailable' in p.locator('#regionGpsStatus').text_content(), (p.locator('#regionGpsStatus').text_content(),p.evaluate('gpsCallbacks.length'),errors)
 p.evaluate("gpsMode='deny'")
 track.click()
 assert track.inner_text()=='Start GPS' and p.evaluate('gpsCleared.join(",")==="23"')
 p.evaluate("gpsMode='live'")
 track.click()
 p.evaluate("gpsCallbacks.at(-1).ok(null);gpsCallbacks.at(-1).fail({code:3});gpsCallbacks[1].fail({code:1});")
 assert track.inner_text()=='Stop GPS' and p.evaluate('gpsCleared.join(",")==="23"')
 p.evaluate("gpsCallbacks.at(-1).ok({timestamp:Date.now(),coords:{latitude:3.1,longitude:101.7,accuracy:8}})")
 assert 'GPS ±8' in p.locator('#regionGpsStatus').text_content()
 p.evaluate("online=true;dispatchEvent(new Event('online'))")
 p.wait_for_function("document.querySelector('#fallbackStatus').textContent.includes('finish or stop')")
 assert p.evaluate('integration.state().hasViewer')
 track.click()
 assert p.evaluate('gpsCleared.join(",")==="23,42"')
 p.evaluate("dispatchEvent(new Event('online'))")
 p.wait_for_function('!integration.state().active')
 assert p.evaluate('returnedView.center.every(Number.isFinite)&&returnedView.span>0')
 assert not errors,errors
 b.close()
print('PASS: online/offline fallback, camera return and offline GPS retry, recovery and active-session protection (simulated connectivity)')
