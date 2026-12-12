#!/usr/bin/env python3
"""Stage the existing offline web engine for APK assets; never package credentials or server sources."""
import argparse, pathlib, shutil, hashlib, json
ROOT=pathlib.Path(__file__).resolve().parent.parent
PAGES=['offline-area.html','offline-nav.html','offline-vector.html','offline-rail.html','offline-search.html','offline.html','stations.html','emergency.html','app.webmanifest']
def patch(path,old,new):
    s=path.read_text(); n=s.count(old)
    if n!=1:raise ValueError(f'{path.name}: expected one patch marker, found {n}')
    path.write_text(s.replace(old,new,1))
def validate_vector_bundle(vendor,allow_missing_vector=False):
    vendor=pathlib.Path(vendor);manifest=vendor/'manifest.json'
    if manifest.exists():
        m=json.loads(manifest.read_text()); files=m.get('files',{})
        if m.get('version')!='6.4.1' or not {'maplibre-gl.mjs','maplibre-gl-worker.mjs','maplibre-gl.css'}<=files.keys():raise ValueError('Invalid MapLibre version or required files')
        import re
        for name,info in files.items():
            if not re.fullmatch(r'maplibre-gl(?:-[a-z0-9-]+)?\.mjs|maplibre-gl\.css',name):raise ValueError('Unsafe vector filename')
            p=vendor/name
            if not p.is_file() or p.is_symlink() or p.stat().st_size!=info['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=info['sha256']:raise ValueError('MapLibre file failed integrity check')
    elif not allow_missing_vector:raise ValueError('Install MapLibre first: python3 scripts/install-offline-maplibre.py')
    return manifest.exists()
def stage_home(dest):
    """Independent Android home; never alter or delete the legacy offline engine."""
    home=dest/'home';home.mkdir()
    for directory in ('assets','data'):
        shutil.copytree(ROOT/directory,home/directory,ignore=lambda p,n:[x for x in n if x.startswith('.') or (pathlib.Path(p)/x).is_symlink()])
    shutil.copy2(ROOT/'app.webmanifest',home/'app.webmanifest')
    page=home/'index.html';shutil.copy2(ROOT/'index.html',page)
    for name in ('android-map-home.js','android-map-home.css'):
        shutil.copy2(ROOT/'android/workspace'/name,home/'assets'/name)
    # Browser viewport ownership must never leak into the bundled Android home,
    # even when a test or vendor WebView reports an ordinary browser user agent.
    patch(page,'<link rel="stylesheet" href="./assets/platform-viewport.css"><script defer src="./assets/platform-viewport.js"></script>','')
    patch(page,'<body>', '<body><p id="androidConnection" role="status" hidden></p>')
    patch(page,'</head>', '<script>try{sessionStorage.setItem("marauder-intro-seen","1")}catch{}</script><link rel="stylesheet" href="./assets/android-map-home.css"></head>')
    patch(page,'<button id="mapRetry" type="button" hidden>', '<section id="androidGpsFallback" hidden><p id="androidGpsStatus" role="status">GPS available independently of the map.</p><button id="androidGpsStart" type="button">Use GPS location</button></section><button id="mapRetry" type="button" hidden>')
    # The offline GPS watcher owns Locate after a disconnect. Discard any preceding
    # online one-shot response, including one that arrives after reconnecting.
    patch(page,'let locationEpoch=0;', "let locationEpoch=0;window.addEventListener('offline',()=>{locationEpoch++;if(navigator.onLine===false&&androidLocateMarker){androidLocateMarker.remove();markers=markers.filter(m=>m!==androidLocateMarker);androidLocateMarker=null;}});")
    # Do not direct Android users into the manually downloaded map UI.
    patch(page,"No nearby saved matches. Open a downloaded map to search all its sections.","No nearby saved matches. Reconnect to search for more places.")
    # On Android the weather panel must not promise a request when the map is offline.
    patch(page,"async function loadWeather(force=false){", """function showAndroidWeatherOffline(){
 wxPillText.textContent='☁ Weather offline';
 const content=$('weatherContent');
 if(!content.querySelector('.weather-cards'))content.textContent='No forecast available offline. Reconnect to check local weather.';
}
async function loadWeather(force=false){""")
    patch(page,"if(navigator.onLine===false){wxPillText.textContent='☁ Weather offline';return;}", "if(navigator.onLine===false){showAndroidWeatherOffline();return;}")
    patch(page,"clearTimeout(wxRetry);wxPillText.textContent='☁ Weather offline';});", "clearTimeout(wxRetry);showAndroidWeatherOffline();});")
    # Browser HTTP caching follows provider headers. Give the renderer a brief
    # opportunity to draw usable cached data, but never claim coverage on a blank frame.
    patch(page,"if(navigator.onLine===false)fail('Internet connection lost');", "")
    patch(page,"if(ready)return;if(mapProvider==='vector')useBasic", "if(ready)return;if(navigator.onLine===false){fail('No usable cached map frame');return;}if(mapProvider==='vector')useBasic")
    patch(page,"else fail('No visible map pixels received');},35000);", "else fail('No visible map pixels received');},navigator.onLine===false?5000:35000);")
    patch(page,"report('native map constructed');arm();if(navigator.onLine===false)fail('Internet connection unavailable');else pollTimer=setTimeout(poll,500);",
           "report('native map constructed');window.addEventListener('offline',()=>{if(!ready&&!stopped)arm();});window.addEventListener('online',()=>{if(!ready&&!stopped)arm();});arm();pollTimer=setTimeout(poll,500);")
    patch(page,"renders=0,sourceEvents=0,lastSample={colors:0},featureCount=0,lastError='',pollTimer=null;","renders=0,sourceEvents=0,lastSample={colors:0},featureCount=0,lastError='',pollTimer=null,lastFrameProbe=-Infinity,frameProbeTimer=null;")
    patch(page,"if(ready||stopped)return;inspectFrame();if(ready)return;if(navigator.onLine===false){fail('No usable cached map frame');return;}","if(ready||stopped)return;inspectFrame(true);if(ready)return;if(navigator.onLine===false){fail('No usable cached map frame');return;}")
    patch(page,"renders=0;sourceEvents=0;featureCount=0;lastSample={colors:0};","renders=0;sourceEvents=0;featureCount=0;lastSample={colors:0};lastFrameProbe=-Infinity;")
    patch(page,"function inspectFrame(){if(stopped||ready)return;try{","function inspectFrame(force=false){if(stopped||ready)return;const now=performance.now(),remaining=200-(now-lastFrameProbe);if(force!==true&&remaining>0){if(frameProbeTimer===null)frameProbeTimer=setTimeout(()=>{frameProbeTimer=null;inspectFrame(true);},remaining);return;}clearTimeout(frameProbeTimer);frameProbeTimer=null;lastFrameProbe=now;try{")
    patch(page,"map.on('load',()=>{loaded=true;inspectFrame();});","map.on('load',()=>{loaded=true;inspectFrame(true);});")
    patch(page,"function stopPoll(){clearTimeout(pollTimer);pollTimer=null;}","function stopPoll(){clearTimeout(pollTimer);pollTimer=null;clearTimeout(frameProbeTimer);frameProbeTimer=null;}")
    patch(page,"Retry the online map or open a downloaded map.", "Reconnect and retry the map.")
    patch(home/'assets/map-rescue.js',"window.addEventListener('offline',()=>{ready=false;view?.close();});","window.addEventListener('offline',()=>{view?.close();});")
    # RC179: initial wheelchair selection prefers fewer documented barriers, but all options remain selectable.
    patch(page,"function renderTransit(result,o,d,out,selected=0){","function renderTransit(result,o,d,out,selected=null){if(selected===null)selected=$('railAccessibleWalk')?.checked?(window.AccessJourney?.preferredOption(result.options,window.AccessJourneyUI?.records()||[])??0):0;")
    patch(page,"['Fewest changes',x=>x.boardings]];","['Fewest changes',x=>x.boardings],['Latest buffered start',x=>Number.isFinite(x.safeChain?.departure)?-x.safeChain.departure:NaN]];")
    patch(page,"scheduled option(s) · Timetable estimates, including waits</div>';","scheduled option(s) · Timetable estimates, including waits</div>';if($('railAccessibleWalk')?.checked){const note=document.createElement('p');note.className='hint';note.textContent='Wheelchair preference: initial option prioritises fewer documented barriers. Accessibility is not guaranteed; compare options and confirm with staff.';out.append(note);}")
    # RC190: shared search code selects the native or browser memory cache.
    patch(page,'if(!window.OfflineMainMap||!window.indexedDB)return;', 'if(true)return;')
    patch(page,"const b=document.createElement('button');b.type='button';b.className='btn';b.textContent='Save offline';", "const b=document.createElement('button');b.type='button';b.className='btn';b.hidden=true;b.textContent='Save offline';")
    patch(page,'if(window.AndroidHandoff?.eligible({android:', 'if(false&&window.AndroidHandoff?.eligible({android:')
    patch(page,'</body>','<script src="./assets/android-map-home.js"></script></body>')
    # The home is bundled; do not install a website service worker or force tile caching.
    (home/'assets/offline-init.js').write_text("window.verifyCurrentOfflineShell=async()=>false;window.prepareOfflineJourney=async()=>{throw Error('Manual offline maps are paused.');};")
    patch(home/'assets/maplibre-loader.js',"return attempt(base,false);","throw Error('Bundled map engine unavailable.');")
    patch(page,"function status(s){$('status').textContent=s}","function status(s){$('status').textContent=s}function allowAndroidRoutePlanning(){if(navigator.onLine!==false)return true;const b=$('androidConnection');if(b)b.textContent='No internet · existing route retained; reconnect to calculate a new route';return false;}")
    patch(page,"async function calculateDrivingRoute(){","async function calculateDrivingRoute(){if(!allowAndroidRoutePlanning())return;")
    patch(page,"async function standaloneWalk(originOverride=null,destinationOverride=null,walkProfile='normal',savedRestrictions=null,avoidWalkPoints=undefined,precomputed=null,comfortPreference=null){","async function standaloneWalk(originOverride=null,destinationOverride=null,walkProfile='normal',savedRestrictions=null,avoidWalkPoints=undefined,precomputed=null,comfortPreference=null){if(!allowAndroidRoutePlanning())return;")
    patch(page,"async function mobilityRoute(mode){","async function mobilityRoute(mode){if(!allowAndroidRoutePlanning())return;")
    patch(page,"$('railRouteBtn').onclick=async()=>{","$('railRouteBtn').onclick=async()=>{if(!allowAndroidRoutePlanning())return;")
    patch(page,"function replanTransitHere(point){","function replanTransitHere(point){if(!allowAndroidRoutePlanning())return;")
    patch(page,"async function verifyWalks(j,out,btn){","async function verifyWalks(j,out,btn){if(!allowAndroidRoutePlanning())return;")
    patch(page,"{refreshWalk,refreshWalkOffline,onWalkUpdate:","{refreshWalk,onWalkUpdate:")
    patch(home/'assets/transit-guide-ui.js',"$('tgReplan').onclick=()=>{let s=session;","$('tgReplan').onclick=()=>{if(navigator.onLine===false){walkMessage('No internet · continue with the existing journey or reconnect to replan.');return;}let s=session;")
    patch(home/'assets/lane-ui.js',"function offerValid(o){return o&&","function offerValid(o){return navigator.onLine!==false&&o&&")
    # RC179: the shared rerouting guard already checks offline state.
    patch(home/'assets/lane-ui.js',"window.addEventListener('pagehide',()=>{if(watch!==null)window.NavigationRecovery?.capture();stop();});","window.addEventListener('offline',()=>{if(navigator.onLine!==false)return;cancelCheck();if(pending){const interrupted=pending;pending=null;pendingFix=null;pendingReading=-Infinity;interrupted.abort('connection-lost');blank('Internet lost. Previous route retained. Follow road signs.');}});window.addEventListener('pagehide',()=>{if(watch!==null)window.NavigationRecovery?.capture();stop();});")
    patch(home/'assets/lane-ui.js',"}catch{if(token===generation)blank('Alternative unavailable. Previous route retained.');}","}catch{if(token===generation&&!(controller.signal.aborted&&controller.signal.reason==='connection-lost'))blank('Alternative unavailable. Previous route retained.');}")
    patch(home/'assets/transit-guide-ui.js',"function walkMessage(v){","window.addEventListener('offline',()=>{if(navigator.onLine!==false||!walkController)return;const interrupted=walkController;walkController=null;interrupted.abort('connection-lost');walkMessage('Internet lost. Current walking path retained.');});function walkMessage(v){")
    patch(home/'assets/transit-guide-ui.js',"}catch(e){if(session===active&&current()===s&&watch!==null){walkFailures++;","}catch(e){if(session===active&&current()===s&&watch!==null&&!(controller.signal.aborted&&controller.signal.reason==='connection-lost')){walkFailures++;")
    patch(home/'assets/mobility-guide-ui.js',"async function reroute(manual){if(!active||inflight)return;","async function reroute(manual){if(!active||inflight)return;if(navigator.onLine===false){if(manual)state.textContent='No internet. Current route retained; reconnect to replan.';return;}")
    patch(home/'assets/mobility-guide-ui.js',"if(!localPreview||!active)return;","if(!localPreview||!active||navigator.onLine===false)return;")
    patch(home/'assets/mobility-guide-ui.js',"current={stop:halt};return {stop:halt,getRoute:()=>core.getRoute()};}window.MobilityGuideUI={mount,stop};window.addEventListener('pagehide',stop);","current={stop:halt,active:()=>active,connectionLost(){if(!active)return;clearLocal();if(inflight){cancelReplan();replan.disabled=!core.getFix();state.textContent='Internet lost. Current route retained.';}}};return {stop:halt,getRoute:()=>core.getRoute()};}window.MobilityGuideUI={mount,stop,active:()=>!!current?.active()};window.addEventListener('offline',()=>{if(navigator.onLine===false)current?.connectionLost();});window.addEventListener('pagehide',stop);")
    patch(page,"return document.querySelector('.app').classList.contains('nav-active')||!$('transitGuide').hidden;","return document.querySelector('.app').classList.contains('nav-active')||!$('transitGuide').hidden||!!window.MobilityGuideUI?.active?.();")
    patch(home/'assets/lane-ui.js',"if(auto&&check.ready&&!localPreview&&navigator.onLine===false&&now-localAttempt>30000&&speed!==null&&speed<=3)prepareLocal();","")
    patch(home/'assets/lane-ui.js',"Off route · offline. Stop safely to check downloaded paths; follow road signs.","Off route · offline. Current route retained; follow road signs.")
    # Android-only: track an initial drive search without resetting a previously completed GPS session.
    patch(page,'function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}',"function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}let androidInitialDrive=null;window.addEventListener('offline',()=>{const job=androidInitialDrive;if(navigator.onLine!==false||!job)return;androidInitialDrive=null;if(!valid(job.token))return;job.controller.abort('connection-lost');if(!offlineHandoffSource?.button?.isConnected)job.out.textContent='Route search interrupted. Reconnect, then tap Find driving route to try again.';status('Route search interrupted by loss of internet.');});")
    patch(page,'async function calculateDrivingRoute(){if(!allowAndroidRoutePlanning())return;',"async function calculateDrivingRoute(){if(!allowAndroidRoutePlanning())return;if(window.SmartHooks?.active?.())return status('Stop guidance safely before searching for a new driving route.');")
    patch(page,"let t=beginRoute('drive'),out=$('routeResults'),pref=document.querySelector('input[name=tollMode]:checked').value;","""const pref=document.querySelector('input[name=tollMode]:checked').value,key=JSON.stringify([a,b,pref,$('driveAt')?.value,selectedPlaces.from?.coord,selectedPlaces.to?.coord,a.toLowerCase()==='my location'?userPos:null]);
 if(androidInitialDrive?.key===key&&valid(androidInitialDrive.token))return;
 let t=beginRoute('drive'),out=$('routeResults');androidInitialDrive={token:t,controller:routeAbort,out,key};""")
    patch(page,"driveRoutes=ranked.routes.map(r=>({...r,drivePreference:pref}));if(!driveRoutes.length)throw Error('No valid driving route');","const prepared=ranked.routes.map(r=>({...r,drivePreference:pref}));if(!prepared.length)throw Error('No valid driving route');")
    patch(page,'await enrichDriving(driveRoutes);if(!valid(t))return;fromCoord=o.coord;','await enrichDriving(prepared);if(!valid(t))return;driveRoutes=prepared;fromCoord=o.coord;')
    patch(page,'status(e.message)}}};\nfunction offlineRouteSaveButton','status(e.message)}}finally{if(androidInitialDrive?.token===t)androidInitialDrive=null;}};\nfunction offlineRouteSaveButton')
    # Android only: stop pending timetable work without replacing already visible rail geometry.
    patch(page,'function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}let androidInitialDrive=null;',"function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}const androidVisibleRailReference=new WeakMap();let androidInitialRail=null;window.addEventListener('offline',()=>{const job=androidInitialRail;if(navigator.onLine!==false||!job)return;androidInitialRail=null;if(!valid(job.token))return;job.controller.abort('connection-lost');job.onLost();});let androidInitialDrive=null;")
    patch(page,"$('railRouteBtn').onclick=async()=>{if(!allowAndroidRoutePlanning())return;","$('railRouteBtn').onclick=async()=>{if(!allowAndroidRoutePlanning())return;if(window.SmartHooks?.active?.())return status('Stop guidance safely before searching for public transport.');")
    patch(page,"let t=beginRoute('rail'),out=$('railRouteResults');", """const railAccess=$('railAccessibleWalk')?.checked===true,key=JSON.stringify([a,b,$('departAt').value,[...avoidedServices].sort(),railAccess,railAccess?wheelPreferences():null,selectedPlaces.from?.coord,selectedPlaces.to?.coord,a.toLowerCase()==='my location'?userPos:null]);
 if(androidInitialRail?.key===key&&valid(androidInitialRail.token))return;
 let t=beginRoute('rail'),out=$('railRouteResults');""")
    patch(page,'let fallback=null,o,d;try{[o,d]=await',"let fallback=null,o,d;androidInitialRail={token:t,controller:routeAbort,key,onLost(){const notice=out.querySelector('#scheduleState'),shown=androidVisibleRailReference.get(out);if(fallback&&shown&&notice?.isConnected){notice.textContent='Internet lost. This map route is a reference; timetable and connections are not verified.';if(!out.querySelector('.transit-guide-start'))window.TransitGuide?.attach(shown.journey,out,replanTransitHere,null,{recoveryDestination:shown.destination});status('Rail reference retained · timetable unverified');}else{out.textContent='Timetable search interrupted. Reconnect, then search again.';status('Timetable search interrupted by loss of internet.');}}};try{[o,d]=await")
    patch(page,"status('Public transport search unavailable');showResults(out);}};","status('Public transport search unavailable');showResults(out);}finally{if(androidInitialRail?.token===t)androidInitialRail=null;}};")
    patch(page,'n.textContent=message;out.append(n);for(let l of j.legs)','n.textContent=message;out.append(n);androidVisibleRailReference.set(out,{journey:j,destination:d});for(let l of j.legs)')
    # One in-place style retry when an offline launch reconnects before the first frame.
    patch(page,'pollTimer=null,lastFrameProbe=-Infinity,frameProbeTimer=null;','pollTimer=null,lastFrameProbe=-Infinity,frameProbeTimer=null,startupOfflineSeen=navigator.onLine===false,startupRetryUsed=false,startupRetryTimer=null;')
    patch(page,'function stopPoll(){clearTimeout(pollTimer);pollTimer=null;clearTimeout(frameProbeTimer);frameProbeTimer=null;}','function stopPoll(){clearTimeout(pollTimer);pollTimer=null;clearTimeout(frameProbeTimer);frameProbeTimer=null;clearTimeout(startupRetryTimer);startupRetryTimer=null;}')
    patch(page,"report('native map constructed');window.addEventListener('offline',()=>{if(!ready&&!stopped)arm();});window.addEventListener('online',()=>{if(!ready&&!stopped)arm();});arm();pollTimer=setTimeout(poll,500);","report('native map constructed');\n window.addEventListener('offline',()=>{if(ready||stopped)return;startupOfflineSeen=true;clearTimeout(startupRetryTimer);startupRetryTimer=null;arm();});\n window.addEventListener('online',()=>{if(ready||stopped)return;arm();if(!startupOfflineSeen||startupRetryUsed||startupRetryTimer!==null)return;\n startupRetryTimer=setTimeout(()=>{startupRetryTimer=null;if(ready||stopped||navigator.onLine===false)return;inspectFrame(true);if(ready)return;startupRetryUsed=true;styleLoaded=loaded=false;renders=sourceEvents=featureCount=0;lastSample={colors:0};lastFrameProbe=-Infinity;lastError='';notice('Connection restored · opening map');\n try{map.setStyle(mapProvider==='vector'?vectorUrl:MapHealth.basicStyle(),{diff:false});report('retry on restored connection');arm();}catch(e){fail(e.message);}\n },500);});arm();pollTimer=setTimeout(poll,500);")
    # Avoid starting a duplicate image renderer while the Android main renderer is retrying.
    patch(home/'assets/map-rescue.js',"window.addEventListener('online',()=>{if(!ready&&!suppressed&&!opened)open(false);});","window.addEventListener('online',()=>{if(navigator.onLine!==false&&!ready&&!suppressed&&!opened&&!$('mapRetry')?.hidden)open(false);});")
    patch(home/'assets/map-rescue.js','setTimeout(()=>{if(!ready&&!suppressed&&!opened)open(false);},2500)',"setTimeout(()=>{if(navigator.onLine!==false&&!ready&&!suppressed&&!opened)open(false);},2500)")
    # Android: an unfinished walking or mobility search cannot publish after connectivity loss.
    patch(page,'function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}',"function valid(t){return t.id===routeEpoch&&!t.signal.aborted;}let androidProfileSearch=null;function trackAndroidProfileSearch(t,out){androidProfileSearch={token:t,controller:routeAbort,out};}function finishAndroidProfileSearch(t){if(androidProfileSearch?.token===t)androidProfileSearch=null;}window.addEventListener('offline',()=>{const job=androidProfileSearch;if(navigator.onLine!==false||!job)return;androidProfileSearch=null;if(!valid(job.token))return;job.controller.abort('connection-lost');if(!offlineHandoffSource?.button?.isConnected)job.out.textContent='Route search interrupted. Reconnect, then find the route again.';status('Route search interrupted by loss of internet.');});")
    patch(page,"if(!allowAndroidRoutePlanning())return;\n  if(document.querySelector('.app').classList.contains('nav-active'))return;","if(!allowAndroidRoutePlanning())return;\n  if(window.SmartHooks?.active?.())return status('Stop guidance safely before searching for a new walking route.');")
    patch(page,"let t=beginRoute('drive'),out=$('routeResults');\n  out.textContent='Finding mapped pedestrian route…';","let t=beginRoute('drive'),out=$('routeResults');trackAndroidProfileSearch(t,out);\n  out.textContent='Finding mapped pedestrian route…';")
    patch(page,"status('Walking route unavailable');\n    }\n  }\n}","status('Walking route unavailable');\n    }\n  }finally{finishAndroidProfileSearch(t);}\n}")
    patch(page,'async function mobilityRoute(mode){if(!allowAndroidRoutePlanning())return;',"async function mobilityRoute(mode){if(!allowAndroidRoutePlanning())return;if(window.SmartHooks?.active?.())return status('Stop guidance safely before searching for a new route.');")
    patch(page,"out.textContent='Finding '+label.toLowerCase()+' route…';showResults(out);try","trackAndroidProfileSearch(t,out);out.textContent='Finding '+label.toLowerCase()+' route…';showResults(out);try")
    patch(page,"out.textContent=e.message;status(label+' route unavailable');}}}","out.textContent=e.message;status(label+' route unavailable');}}finally{finishAndroidProfileSearch(t);}}")
    patch(page, "document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{if(t.dataset.tab==='drive')", "document.querySelectorAll('.tab').forEach(t=>t.onclick=()=>{if(window.SmartHooks?.active?.())return status('Stop active guidance before changing transport mode.');if(t.dataset.tab==='drive')")
    patch(page,"function selectRoadProfile(profile){if(document.querySelector('.app').classList.contains('nav-active')||!$('transitGuide').hidden)",'function selectRoadProfile(profile){if(window.SmartHooks?.active?.())')
    # Starting from GPS on a walking preview has a separate one-shot location callback.
    # Commit position and request a route only if that same preview and online session remain current.
    patch(page,"userPos=[p.coords.longitude,p.coords.latitude];addMarker(userPos,'#1aaf72','Your location');resolve({name:'Current location',coord:userPos});", "resolve({name:'Current location',coord:[p.coords.longitude,p.coords.latitude]});")
    patch(page,"myLocBtn.onclick=async()=>{try{myLocBtn.disabled=true;const current=await getCurrentWalkingOrigin();$('from').value='My location';fromCoord=current.coord;await standaloneWalk(current,d,walkProfile,wheelRestrictions,avoidWalkPoints,null,comfortPreference);}catch(err){status(err.message||'Location unavailable')}finally{myLocBtn.disabled=false}};",
          "myLocBtn.onclick=async()=>{if(!allowAndroidRoutePlanning())return;if(window.SmartHooks?.active?.())return status('Stop guidance safely before changing the route origin.');const id=++locationEpoch,fromText=$('from').value,toText=$('to').value;const currentPreview=()=>id===locationEpoch&&navigator.onLine!==false&&valid(t)&&myLocBtn.isConnected&&!window.SmartHooks?.active?.()&&$('from').value===fromText&&$('to').value===toText;try{myLocBtn.disabled=true;const current=await getCurrentWalkingOrigin();if(!currentPreview())return;userPos=current.coord;if(mapReady)addMarker(userPos,'#1aaf72','Your location');$('from').value='My location';fromCoord=current.coord;await standaloneWalk(current,d,walkProfile,wheelRestrictions,avoidWalkPoints,null,comfortPreference);}catch(err){if(currentPreview())status(err.message||'Location unavailable')}finally{myLocBtn.disabled=false}};")
    # A visible transit option can still be filling in optional mapped walking links.
    # Cancel pre-disconnect work, including replies delivered after a fast reconnect.
    patch(page,"async function hydrateTransitWalks(j,onupdate=()=>{}){let tasks=", """const androidTransitHydrations=new Set();
window.addEventListener('offline',()=>{if(navigator.onLine===false)for(const job of androidTransitHydrations)job.abort('connection-lost');});
async function hydrateTransitWalks(j,onupdate=()=>{},{refresh=false,current=()=>true}={}){const controller=new AbortController(),signal=controller.signal;
 if(navigator.onLine===false)controller.abort('offline');else androidTransitHydrations.add(controller);
 const deadline=setTimeout(()=>controller.abort('timeout'),12000);
 try{let tasks=""")
    patch(page,"if(!['walk','transfer'].includes(leg.kind)||leg.routeGeometry||!leg.coords?.[0]||!leg.coords?.[1])return;", "if(signal.aborted||!['walk','transfer'].includes(leg.kind)||(!refresh&&leg.routeGeometry)||!leg.coords?.[0]||!leg.coords?.[1])return;")
    patch(page,"wheelRestrictions:j.wheelRestrictions}),signal:AbortSignal.timeout(12000)});let x=await r.json();if(!r.ok", "wheelRestrictions:j.wheelRestrictions}),signal});let x=await r.json();if(signal.aborted||navigator.onLine===false||!current()||!r.ok")
    patch(page,"await Promise.all([...tasks,loadOSMRail(),loadPreparedShapes()]);projectTransitFeatures(j);onupdate();return j}", "await Promise.all([...tasks,loadOSMRail(),loadPreparedShapes()]);projectTransitFeatures(j);onupdate();return j;}finally{clearTimeout(deadline);androidTransitHydrations.delete(controller);}}")
    # Keep last mapped paths visible while explicitly looking for replacements.
    patch(page,"btn.disabled=true;try{for(let l of j.legs)if(['walk','transfer'].includes(l.kind)){delete l.routeGeometry;delete l.walkSteps;delete l.routedDistance;delete l.routedMinutes;delete l.routedViaAccess;}await hydrateTransitWalks(j);if(!btn.isConnected||activeMode!=='rail')return;",
          "btn.disabled=true;try{const current=()=>btn.isConnected&&activeMode==='rail';await hydrateTransitWalks(j,()=>{},{refresh:true,current});if(!current())return;")
    # In Android, retaining the current route in memory does not open or save to the legacy offline library.
    patch(page,"wrap.className='rc80-save-action';wrap.append(b);","wrap.className='rc80-save-action';wrap.hidden=true;wrap.style.setProperty('display','none','important');wrap.append(b);")
    patch(page,"(()=>{const n=document.getElementById('offlineHandoff');","(()=>{return;const n=document.getElementById('offlineHandoff');")
    # Android passenger guide must not recommend a stair-only access point in step-free mode.
    patch(home/'assets/transit-guide-ui.js',"let access=s.phase==='board'?C.accessChoice(l.boardingAccess,prevWalk?.coords?.[0]||l.stopCoords?.[0]):s.phase==='ride'?C.accessChoice(l.alightingAccess,nextWalk?.coords?.at(-1)||l.stopCoords?.at(-1)):walking&&upcoming?C.accessChoice(upcoming.boardingAccess,l.coords?.[0]||upcoming.stopCoords?.[0]):null;",
          "const stepFree=session.journey.walkProfile==='wheelchair',chooseAccess=(list,ref,station)=>stepFree&&!station?null:C.accessChoice(list,ref,stepFree,stepFree?station:null);let access=s.phase==='board'?chooseAccess(l.boardingAccess,prevWalk?.coords?.[0]||l.stopCoords?.[0],l.stopCoords?.[0]):s.phase==='ride'?chooseAccess(l.alightingAccess,nextWalk?.coords?.at(-1)||l.stopCoords?.at(-1),l.stopCoords?.at(-1)):walking&&upcoming?chooseAccess(upcoming.boardingAccess,l.coords?.[0]||upcoming.stopCoords?.[0],upcoming.stopCoords?.[0]):null;")
    patch(home/'assets/transit-guide-ui.js',"if(walking&&l.routedViaAccess&&l.accessPoint&&!l.recoveredFromExit)access=l.accessPoint;if(s.phase==='ride'&&nextWalk?.accessRole==='exit'&&nextWalk.accessPoint)access=nextWalk.accessPoint;",
          "if(walking&&l.routedViaAccess&&l.accessPoint&&!l.recoveredFromExit&&(!stepFree||l.accessPoint.accessible===true))access=l.accessPoint;if(s.phase==='ride'&&nextWalk?.accessRole==='exit'&&nextWalk.accessPoint&&(!stepFree||nextWalk.accessPoint.accessible===true))access=nextWalk.accessPoint;")
    patch(home/'assets/transit-guide-ui.js',"'Exact entrance/exit not published. Showing station/stop location only; follow local signs.'",
          "stepFree?'Step-free entrance/exit not confirmed. Showing station/stop location only; check signs or ask staff.':'Exact entrance/exit not published. Showing station/stop location only; follow local signs.'")
    # Android map-first UI shows safe, plain status instead of raw renderer messages.
    patch(page,'<details class="tool-drawer"><summary>Map display</summary>','<details class="tool-drawer" id="androidMapCheck"><summary>Map status</summary><dl><dt>Connection</dt><dd id="androidCheckConnection">Checking</dd><dt>Map</dt><dd id="androidCheckMap">Opening</dd><dt>Route</dt><dd id="androidCheckRoute">No route loaded</dd><dt>GPS</dt><dd id="androidCheckGPS">Not running</dd></dl><p class="meta">Shown from this session only. Opening this status sends no requests.</p></details><details class="tool-drawer"><summary>Map display</summary>')
    patch(page,"'No usable online map was rendered. '+(mapErrorDetail?mapErrorDetail+' · ':'')+'Reconnect and retry the map.'","'No usable map was drawn. Check your connection and retry the map.'")
    patch(home/'assets/map-rescue.js',"detail.textContent=`Image tiles: ${loaded} loaded, ${failed} failed, ${all.length-loaded-failed} pending. Main renderer: ${ready?'reported ready':'not ready'}. ${lastError?'Last application error: '+lastError:''} Frame repair 5: ${JSON.stringify(window.__marauderMapFrame||{phase:'main startup has not reported'})}`;","detail.textContent=ready?'Full map ready. Tap Try full map to return.':loaded?'Full map unavailable. Showing the simpler map for now.':'Full map not ready. If the map stays blank, check your connection and retry.';")
    # One canvas size observer plus frame-coalesced UI changes; fit a route using live dimensions.
    patch(page,'let mapReady=false,mapStartupTimer=null,mapResizeObserver=null,mapProvider="vector",mapErrorDetail="";','let mapReady=false,mapStartupTimer=null,mapResizeObserver=null,mapProvider="vector",mapErrorDetail="";\nlet androidMapSize=null,androidResizeFrame=null;\nfunction syncAndroidMapResize(){\n const renderer=map,el=renderer?.getContainer?.();if(!el)return;\n const width=el.clientWidth,height=el.clientHeight,dpr=window.devicePixelRatio||1;\n if(!width||!height)return;\n if(androidMapSize?.renderer===renderer&&width===androidMapSize.width&&height===androidMapSize.height&&dpr===androidMapSize.dpr)return;\n renderer.resize();androidMapSize={renderer,width,height,dpr};\n}\nfunction queueAndroidMapResize(){if(androidResizeFrame===null)androidResizeFrame=requestAnimationFrame(()=>{androidResizeFrame=null;syncAndroidMapResize();});}\nwindow.addEventListener(\'resize\',queueAndroidMapResize);')
    patch(page,'if(ready){clearTimeout(mapStartupTimer);requestAnimationFrame(()=>map?.resize?.());','if(ready){clearTimeout(mapStartupTimer);queueAndroidMapResize();')
    patch(page,'canvasContextAttributes:{preserveDrawingBuffer:true},attributionControl:{compact:true}','canvasContextAttributes:{preserveDrawingBuffer:true},attributionControl:{compact:true},trackResize:false')
    patch(page,'try{map.resize?.();map.triggerRepaint?.();}','try{syncAndroidMapResize();map.triggerRepaint?.();}')
    patch(page,'mapResizeObserver=new ResizeObserver(()=>map?.resize?.());','mapResizeObserver=new ResizeObserver(queueAndroidMapResize);')
    patch(page,"map=null;mapAvailability('failed');","map=null;androidMapSize=null;mapAvailability('failed');")
    patch(page,"$('mapViewBtn').setAttribute('aria-expanded',String(expanded));map?.resize?.();","$('mapViewBtn').setAttribute('aria-expanded',String(expanded));queueAndroidMapResize();")
    patch(page,"$('sheetSize').setAttribute('aria-label',expanded?'Show more map':'Expand journey details');map?.resize?.();","$('sheetSize').setAttribute('aria-label',expanded?'Show more map':'Expand journey details');queueAndroidMapResize();")
    patch(page,"if(window.ResizeObserver)new ResizeObserver(()=>map?.resize?.()).observe(document.querySelector('.map-wrap'));",'')
    patch(page,"Math.min(78,(start.h+dy)/h*100))+'%');map?.resize?.();","Math.min(78,(start.h+dy)/h*100))+'%');queueAndroidMapResize();")
    patch(page,'map.stop();map.resize?.();let mobile=matchMedia','map.stop();syncAndroidMapResize();let mobile=matchMedia')
    patch(page,'window.WalkMapView={resize(){map?.resize?.();requestAnimationFrame(()=>map?.resize?.());},','window.WalkMapView={resize(){queueAndroidMapResize();},')
    patch(home/'assets/lane-ui.js','requestAnimationFrame(()=>{map.resize?.();updateBubble()});','requestAnimationFrame(()=>{syncAndroidMapResize();updateBubble()});')
    # Existing Android Battery saver opt-in lowers internal render resolution; default remains native.
    patch(page,'function syncAndroidMapResize(){',"function androidMapPixelRatio(){return $('jtBattery')?.checked?Math.min(window.devicePixelRatio||1,1.5):undefined;}\nfunction syncAndroidMapResize(){")
    patch(page,'const width=el.clientWidth,height=el.clientHeight,dpr=window.devicePixelRatio||1;','const width=el.clientWidth,height=el.clientHeight,ratio=androidMapPixelRatio(),dpr=ratio??(window.devicePixelRatio||1);')
    patch(page,'renderer.resize();androidMapSize={renderer,width,height,dpr};','if(renderer.setPixelRatio&&renderer.getPixelRatio?.()!==dpr)renderer.setPixelRatio(ratio);else renderer.resize();\n androidMapSize={renderer,width,height,dpr};')
    patch(page,"window.addEventListener('resize',queueAndroidMapResize);","window.addEventListener('resize',queueAndroidMapResize);\ndocument.addEventListener('DOMContentLoaded',queueAndroidMapResize,{once:true});\n$('jtBattery')?.addEventListener('change',queueAndroidMapResize);")
    patch(page,'attributionControl:{compact:true},trackResize:false','attributionControl:{compact:true},trackResize:false,pixelRatio:androidMapPixelRatio()')
    patch(page,'Battery saver (less map animation, normal screen lock at start)','Battery saver (lighter map rendering, less animation, normal screen lock)')
    patch(page,"startupRetryUsed=false,startupRetryTimer=null;","startupRetryUsed=false,startupRetryTimer=null,androidHasRendered=false,graphicsInterrupted=false;")
    patch(page,"mapAvailability('ready');notice('');$('mapBasicSwitch').hidden=","mapAvailability('ready');notice('');graphicsInterrupted=false;if(androidHasRendered){status(window.SmartHooks?.active?.()?'Map graphics restored · guidance retained':'Map graphics restored');return;}androidHasRendered=true;$('mapBasicSwitch').hidden=")
    patch(page,"map.on('webglcontextlost',()=>fail('Graphics context lost'));","map.on('webglcontextlost',()=>{\n if(graphicsInterrupted&&stopped)return;\n graphicsInterrupted=true;ready=false;stopped=true;stopPoll();clearTimeout(mapStartupTimer);\n lastError='Graphics context lost';lastSample={colors:0};report('waiting for graphics restoration');mapAvailability('loading');notice('Waiting for map graphics to recover…');\n mapStartupTimer=setTimeout(()=>{if(!graphicsInterrupted||!stopped)return;stopped=false;fail('Map graphics did not recover');},8000);\n });\n map.on('webglcontextrestored',()=>{\n if(!graphicsInterrupted)return;\n stopped=false;lastError='';lastFrameProbe=-Infinity;stopPoll();clearTimeout(mapStartupTimer);\n mapAvailability('loading');notice('Recovering map graphics…');report('graphics restored · waiting for visible frame');\n mapStartupTimer=setTimeout(()=>{if(ready||stopped)return;inspectFrame(true);if(!ready)fail('Map graphics did not recover');},8000);\n pollTimer=setTimeout(poll,100);\n });")
    patch(page,"window.addEventListener('offline',()=>{if(ready||stopped)return;startupOfflineSeen=true;","window.addEventListener('offline',()=>{if(ready||stopped||graphicsInterrupted)return;startupOfflineSeen=true;")
    patch(page,"window.addEventListener('online',()=>{if(ready||stopped)return;arm();if(!startupOfflineSeen","window.addEventListener('online',()=>{if(ready||stopped||graphicsInterrupted)return;arm();if(!startupOfflineSeen")
    # Route navigation owns GPS before registering its own watcher, even on the same UI turn.
    for asset in ('lane-ui.js','transit-guide-ui.js'):
        patch(home/'assets'/asset,'registered=navigator.geolocation.watchPosition(','window.AndroidMapHome?.releaseLocateGPS?.();registered=navigator.geolocation.watchPosition(')
    patch(home/'assets/mobility-guide-ui.js','registered=navigator.geolocation.watchPosition(','window.AndroidMapHome?.releaseLocateGPS?.();registered=navigator.geolocation.watchPosition(')
    # Android cycling and motorcycle guidance suspend GPS on pause, keeping the in-memory route and last pin.
    patch(home/'assets/mobility-guide-ui.js','let current=null;function stop()','let current=null,androidForeground=true;function stop()')
    patch(home/'assets/mobility-guide-ui.js',"function clearDisplay(message){state.textContent=message;instruction.textContent=next.textContent=progress.textContent='';replan.disabled=repeat.disabled=true;opts.marker?.(null);}","function clearDisplay(message,keepMarker=false){state.textContent=message;instruction.textContent=next.textContent=progress.textContent='';replan.disabled=repeat.disabled=true;if(!keepMarker){marker=null;opts.marker?.(null);}}")
    patch(home/'assets/mobility-guide-ui.js',"function begin(){if(!navigator.geolocation)return clearDisplay('GPS unavailable.');halt();active=true;const id=++epoch;start.disabled=true;end.disabled=false;state.textContent='Acquiring GPS…';","function begin(){if(!navigator.geolocation)return clearDisplay('GPS unavailable.');halt();active=true;start.disabled=true;end.disabled=false;subscribeAndroidGPS();}\nfunction suspendAndroidGPS(){if(!active)return;epoch++;clearGPSWatch();clearTimeout(timer);timer=null;cancelReplan();stopVoice();core.lost();spoken=null;clearLocal();clearDisplay(marker?'GPS paused · last position shown.':'GPS paused while the map is in the background.',true);}\nfunction subscribeAndroidGPS(){if(!active||watch!==null)return;if(!androidForeground||document.hidden){suspendAndroidGPS();return;}const id=++epoch;state.textContent=marker?'Waiting for fresh GPS · last position shown.':'Acquiring GPS…';")
    patch(home/'assets/mobility-guide-ui.js',"'Waiting for accurate GPS. Guidance paused.');replan.disabled=!core.getFix()","(m.state==='recovering'&&marker?'Waiting for fresh GPS · last position shown.':'Waiting for accurate GPS. Guidance paused.'),m.state==='recovering'&&!!marker);replan.disabled=!core.getFix()")
    patch(home/'assets/mobility-guide-ui.js','opts.marker?.(m.displayCoord);','marker=m.displayCoord;opts.marker?.(marker);')
    patch(home/'assets/mobility-guide-ui.js','current={stop:halt,active:()=>active,connectionLost()','current={stop:halt,active:()=>active,suspendAndroidGPS,subscribeAndroidGPS,connectionLost()')
    patch(home/'assets/mobility-guide-ui.js',"window.addEventListener('pagehide',stop);","window.addEventListener('marauder-android-pause',()=>{androidForeground=false;current?.suspendAndroidGPS();});window.addEventListener('marauder-android-resume',()=>{androidForeground=true;current?.subscribeAndroidGPS();});document.addEventListener('visibilitychange',()=>{if(document.hidden)current?.suspendAndroidGPS();else current?.subscribeAndroidGPS();});window.addEventListener('pagehide',stop);")
    # Reuse the original Locate handler and identifier in the map toolbar.
    html=page.read_text()
    import re
    locate=re.findall(r'<button class="btn" id="locate"[^>]*>.*?</button>',html,re.S)
    if len(locate)!=1:raise ValueError('Expected one original Locate button')
    html=html.replace(locate[0],'')
    anchor='<div class="map-controls">'
    if html.count(anchor)!=1:raise ValueError('Expected one map toolbar')
    html=html.replace(anchor,anchor+locate[0])
    page.write_text(html)
    patch(page,'function showResults(out){','function showResults(out){if(window.AndroidMapHome?.showRouteResults(out))return;')
    patch(page,"out.innerHTML='<div class=\"empty\">Comparing driving routes…</div>';","out.innerHTML='<div class=\"empty\">Comparing driving routes…</div>';showResults(out);")
    patch(page,"</p></div>\x60;status(e.message)}}","</p></div>\x60;status(e.message);showResults(out)}}")
    patch(page,'<div class="map-wrap">','<div class="map-wrap"><p id="androidLocationNotice" role="status" aria-live="polite" hidden></p>')
    patch(page,"()=>reject(Error('Location unavailable — check browser permission or enter a starting point.'))","err=>reject(Error(err?.code===1?'Location permission denied. Check Android app permissions.':err?.code===3?'GPS timed out. Move to an open area and try again.':'GPS fix unavailable. Check location services or enter a starting point.'))")
    patch(page,"status('Location found · GPS ±'+Math.round(fix.accuracy)+' m');","status('Location found · GPS ±'+Math.round(fix.accuracy)+' m');window.AndroidMapHome?.gpsNotice('Location found · GPS ±'+Math.round(fix.accuracy)+' m');")
    patch(page,"if(id===locationEpoch&&$('from').value===original&&activeMode===mode)status(e.message);","if(id===locationEpoch&&$('from').value===original&&$('to').value===originalTo&&routeEpoch===originalRoute&&activeMode===mode&&!window.SmartHooks?.active?.()){status(e.message);window.AndroidMapHome?.gpsNotice(e.message,8000);}")
    patch(page,"async function locate(){const id=++locationEpoch,original=$('from').value,mode=activeMode;","async function locate(){const id=++locationEpoch,original=$('from').value,mode=activeMode,originalTo=$('to').value,originalRoute=routeEpoch;")
    patch(page,"status('Getting your location…');try{const fix=await freshOrigin();","status('Getting your location…');try{const fix=await (window.AndroidMapHome?.acquireLocateFix?.()||freshOrigin());")
    patch(page,"if(id!==locationEpoch||$('from').value!==original||activeMode!==mode)return;userPos=fix.coord;","if(id!==locationEpoch||$('from').value!==original||$('to').value!==originalTo||routeEpoch!==originalRoute||activeMode!==mode||window.SmartHooks?.active?.())return;userPos=fix.coord;")
    # RC177: Locate is a recenter action when a route is already being planned or shown.
    patch(page,"async function locate(){const id=++locationEpoch,","let androidLocateMarker=null;async function locate(){const id=++locationEpoch,")
    patch(page,"userPos=fix.coord;fromCoord=userPos;selectedPlaces.from=null;$('from').value='My location';closeAllAutocomplete();if(mapReady){map.flyTo({center:userPos,zoom:15,pitch:map.getPitch()});window.MapLocationUI?.decorate(addMarker(userPos,'#1aaf72','Your location'),fix,map);}status('Location found · GPS ±'+Math.round(fix.accuracy)+' m');window.AndroidMapHome?.gpsNotice('Location found · GPS ±'+Math.round(fix.accuracy)+' m');", "userPos=fix.coord;const retainRoute=!!(routeAbort||lastFit||driveRoutes.length||hasTransitJourney);if(!retainRoute){fromCoord=userPos;selectedPlaces.from=null;$('from').value='My location';closeAllAutocomplete();}if(mapReady){if(androidLocateMarker&&markers.includes(androidLocateMarker)){androidLocateMarker.remove();markers=markers.filter(m=>m!==androidLocateMarker);}map.flyTo({center:userPos,zoom:15,pitch:map.getPitch()});androidLocateMarker=addMarker(userPos,'#1aaf72','Your location');window.MapLocationUI?.decorate(androidLocateMarker,fix,map);}const message='Location found · GPS ±'+Math.round(fix.accuracy)+' m'+(retainRoute?' · route retained':'');status(message);window.AndroidMapHome?.gpsNotice(message);")
    page.write_text(page.read_text().replace('initial-scale=1,viewport-fit=cover','initial-scale=1'))

def stage(out,allow_missing_vector=False):
    out=out.resolve(); allowed=(ROOT/'android/app/build').resolve()
    if out==allowed or not out.is_relative_to(allowed):raise ValueError('Output must be inside android/app/build')
    vector_installed=validate_vector_bundle(ROOT/'assets/vendor/maplibre',allow_missing_vector)
    if out.exists():shutil.rmtree(out)
    dest=out/'workspace';dest.mkdir(parents=True)
    for page in PAGES:shutil.copy2(ROOT/page,dest/page)
    for directory in ('assets','data'):
        shutil.copytree(ROOT/directory,dest/directory,ignore=lambda p,n:[x for x in n if x.startswith('.') or (pathlib.Path(p)/x).is_symlink()])
    shutil.copy2(ROOT/'android/workspace/android-offline-workspace.js',dest/'assets/android-offline-workspace.js')
    # APK shell is already available offline. Do not register a browser service worker.
    patch(dest/'assets/offline-init.js',"(()=>{'use strict';", "(()=>{'use strict';if(location.hostname==='appassets.androidplatform.net'){const s=document.getElementById('offlineReady'),b=document.getElementById('offlinePrepare');window.verifyCurrentOfflineShell=async()=>true;window.prepareOfflineJourney=async()=>true;if(s)s.textContent='Offline viewer included in Android app. Download map data separately.';if(b){b.textContent='Offline viewer included';b.disabled=true;}for(const [id,url] of [['offlineDownload','offline-area.html?custom=1#customSetup'],['offlineRegional','offline-area.html#regionalSetup']]){const x=document.getElementById(id);if(x&&x!==b)x.onclick=()=>location.assign(url);}return;}")
    patch(dest/'offline-area.html','<script src="./assets/offline-area-picker.js"></script>', '<script src="./assets/android-offline-workspace.js"></script><script src="./assets/offline-area-picker.js"></script>')
    patch(dest/'offline-nav.html','<script src="./assets/offline-nav-ui.js"></script>', '<script src="./assets/android-offline-workspace.js"></script><script src="./assets/offline-nav-ui.js"></script>')
    p=dest/'assets/region-pack-ui.js'
    patch(p,'let db,items=[]','const nativeTarget=window.AndroidOfflineWorkspace.target(location.search);const nativePreviewId=AndroidOfflineWorkspace.previewRouteId(location.search);let nativeCoverage=null,nativePreview=null,nativePreviewCoverage=null;let db,items=[]')
    patch(p,'await action(()=>load(false));const fallbackEntry=', '''await action(()=>load(false));
    if(new URLSearchParams(location.search).has('previewRoute')){
     try{nativePreview=nativePreviewId&&OfflineNav.handoffRoute(localStorage,'#open='+nativePreviewId);}catch{}
     $('regionalSetup').open=true;
     if(!AndroidOfflineWorkspace.mapPreviewURL(nativePreview)){status('Saved driving route not found. Choose a downloaded map manually.');return;}
     for(const id of ['apkReturnSavedRoute','apkReturnSavedRouteInside']){const back=$(id);back.hidden=false;back.href='./offline-nav.html#open='+encodeURIComponent(nativePreview.id);back.onclick=e=>{if(regionalViewer&&!regionalViewer.canSyncCurrentRoute()){e.preventDefault();$('regionGpsStatus').textContent='Stop GPS or the route preview before reopening saved guidance.';}};}
     await action(async()=>{status('Checking downloaded map at the route start…');nativePreviewCoverage=await AndroidOfflineWorkspace.findCoverage(await saved(),nativePreview.points[0],{bounds:RegionalView.bounds,has:(p,c)=>store.has(R.key(p,c)),open:(p,c)=>R.open(p,c,store)});
      if(!nativePreviewCoverage){status('No verified downloaded road section at the route start. Your saved route is unchanged.');return;}
      $('regionSelect').value=ident(nativePreviewCoverage.pack);await refreshSelection();});
     if(nativePreviewCoverage&&!$('regionOpenAll').disabled)$('regionOpenAll').click();
     return;
    }if(!nativeTarget&&new URLSearchParams(location.search).has('lat')){status('Destination outside supported Malaysian map coverage. Choose a saved area manually.');$('regionalSetup').open=true;return;}if(nativeTarget){await action(async()=>{status('Checking saved sections for selected destination…');nativeCoverage=await AndroidOfflineWorkspace.findCoverage(await saved(),nativeTarget,{bounds:RegionalView.bounds,has:(p,c)=>store.has(R.key(p,c)),open:(p,c)=>R.open(p,c,store)});if(nativeCoverage){$('regionSelect').value=ident(nativeCoverage.pack);await refreshSelection();$('regionalSetup').open=true;status('Saved road section verified near destination. Open map, then choose start and calculate a reference route. Full route coverage is not yet confirmed.');}else{$('regionalSetup').open=true;status('No verified saved road section at destination. Return to download mode or choose a different destination.');}});return;}const fallbackEntry=''')
    patch(p,'initialView:recalled()?.id===ident(p)?recalled()?.view:null,','initialCenter:nativeCoverage&&ident(nativeCoverage.pack)===ident(p)?nativeTarget:null,initialDestination:nativeCoverage&&ident(nativeCoverage.pack)===ident(p)?nativeTarget:null,initialRoute:nativePreviewCoverage&&ident(nativePreviewCoverage.pack)===ident(p)?nativePreview:null,initialView:nativePreviewCoverage&&ident(nativePreviewCoverage.pack)===ident(p)?{center:nativePreview.points[0],span:1000,threeD:true,terrain:true,pitch:40}:nativeCoverage?null:recalled()?.id===ident(p)?recalled()?.view:null,')
    p=dest/'assets/regional-view.js'
    patch(p,'initialCenter,initialRoute,initialView,onView','initialCenter,initialRoute,initialView,onView,initialDestination')
    patch(p,"if((first||follow)&&c.accuracy<=25){first=false;center=gps.coord.slice();changed()}","if((first||follow)&&c.accuracy<=25){first=false;center=gps.coord.slice();if(follow&&threeD){bearing=globalThis.AndroidOfflineWorkspace.cameraBearing(bearing,gps);}changed()}")
    patch(p,"if($('regionAutoPreview'))$('regionAutoPreview').checked=false;refresh();return {close,", "if($('regionAutoPreview'))$('regionAutoPreview').checked=false;if(globalThis.AndroidOfflineWorkspace?.valid(initialDestination)&&chunks.some(c=>intersects(bounds(c),[...initialDestination,...initialDestination]))){toPoint=initialDestination.slice();endpoints();if($('regionRouteTools'))$('regionRouteTools').open=true;routeStatus.textContent='Destination restored. Choose start and calculate a reference route when safely stopped.';}refresh();return {close,")
    patch(dest/'offline-area.html','<section id="regionMapView"', '<a id="apkReturnSavedRoute" href="./offline-nav.html" hidden>Back to saved guidance</a><section id="regionMapView"')
    patch(dest/'offline-area.html','<button aria-label="Close downloaded map" id="regionMapClose"', '<a id="apkReturnSavedRouteInside" href="./offline-nav.html" hidden>Saved guidance</a><button aria-label="Close downloaded map" id="regionMapClose"')
    p=dest/'assets/region-pack-ui.js'
    patch(p,"status('Regional map opened.');", "status(nativePreviewCoverage&&ident(nativePreviewCoverage.pack)===ident(p)?'Saved route shown on downloaded map. Coverage may be partial; GPS is off.':'Regional map opened.');")
    p=dest/'assets/regional-view.js'
    patch(p,"const btn=$('regionGPS');if(btn){const active=btn.textContent==='Stop GPS';", "const btn=$('regionGPS');if(btn){const active=btn.textContent==='Stop GPS';const back=$('apkReturnSavedRouteInside');if(back){back.setAttribute('aria-disabled',String(active));if(active)back.title='Stop GPS before reopening saved guidance';else back.removeAttribute('title');}")
    # Android-only route planning shortcuts. Keep the original web application unchanged.
    patch(dest/'offline-area.html','<button id="regionRouteStart" type="button">Set start</button>', '<button id="regionRouteStart" type="button">Set start</button><button id="regionUseGPSStart" type="button">Use GPS start</button>')
    patch(dest/'offline-area.html','<button id="regionSaveParking" type="button" hidden>', '<button id="regionSaveDrive" type="button" hidden>Save &amp; open driving route</button><button id="regionSaveParking" type="button" hidden>')
    p=dest/'assets/regional-view.js'
    patch(p,'function stopPlanner(){replacementFix=null;', "function stopPlanner(){if($('regionUseGPSStart'))$('regionUseGPSStart').disabled=false;replacementFix=null;")
    patch(p,'function removePreview(){', "function removePreview(){if($('regionSaveDrive'))$('regionSaveDrive').hidden=true;")
    patch(p,"if($('regionSaveParking'))$('regionSaveParking').onclick=", """if($('regionUseGPSStart'))$('regionUseGPSStart').onclick=()=>{
      if(closed||watch!==null||routeBusy||rehearsalPoint||railPreview){routeStatus.textContent='Stop GPS or the route preview before choosing a start.';return;}
      if(!navigator.geolocation){routeStatus.textContent='GPS unavailable. Select the start on the map.';return;}
      if(!confirm('Are you safely stopped? Use one GPS reading to set the start point?'))return;
      stopPlanner();const token=routeJob,button=$('regionUseGPSStart');button.disabled=true;routeStatus.textContent='Acquiring a stationary GPS fix…';
      const alive=()=>!closed&&watch===null&&token===routeJob&&!rehearsalPoint&&!railPreview;
      navigator.geolocation.getCurrentPosition(position=>{
        if(!alive())return;button.disabled=false;const point=AndroidOfflineWorkspace.startFix(position);
        if(!point){routeStatus.textContent='Fresh stationary GPS within 15 m not confirmed. Select start manually or retry.';return;}
        if(!chunks.some(c=>intersects(bounds(c),[...point,...point]))){routeStatus.textContent='GPS start is outside this downloaded map. Choose another saved area.';return;}
        clearRailPreview();stopPlanner();removePreview();fromPoint=point;fromLabel='GPS start';setFollow(false);center=point.slice();endpoints();changed();routeStatus.textContent='GPS start selected. Review the destination and calculate a reference route.';
      },()=>{if(alive()){button.disabled=false;routeStatus.textContent='GPS unavailable. Select start manually or retry.';}},{enableHighAccuracy:true,maximumAge:0,timeout:15000});
    };
    if($('regionSaveDrive'))$('regionSaveDrive').onclick=()=>{try{
      if(watch!==null||routeBusy||rehearsalPoint||route!==previewRoute)throw Error('Stop GPS or rehearsal and select a calculated driving preview.');
      const snapshot=AndroidOfflineWorkspace.drivingSnapshot(previewRoute,toPoint,fromLabel);if(globalThis.OfflineCues){snapshot.steps=OfflineCues.cues(previewRoute);snapshot.provider="Local mapped reference (geometry-derived cues)";}const saved=OfflineNav.save(localStorage,snapshot);
      $('regionSaveDrive').hidden=true;routeStatus.textContent='Driving reference saved. Start GPS only when safely stopped.';
      location.href='./offline-nav.html#open='+encodeURIComponent(saved.id);
    }catch(e){routeStatus.textContent=e.message||'Unable to save driving route.';}};
    if($('regionSaveParking'))$('regionSaveParking').onclick=""")
    patch(p,"previewRoute=r;if($('regionSaveParking'))", "previewRoute=r;if($('regionSaveDrive'))$('regionSaveDrive').hidden=r.mode!=='drive';if($('regionSaveParking'))")
    # Changing selected route or place also invalidates a pending one-shot fix.
    patch(p,"routeSelect.onchange=()=>{clearRailPreview();", "routeSelect.onchange=()=>{if($('regionUseGPSStart')?.disabled)stopPlanner();clearRailPreview();")
    patch(p,"const railSelect=e=>{", "const railSelect=e=>{if($('regionUseGPSStart')?.disabled)stopPlanner();")
    patch(p,"function selectPlace(row){", "function selectPlace(row){if($('regionUseGPSStart')?.disabled)stopPlanner();")
    # Starting continuous GPS or a rehearsal invalidates a pending one-shot fix.
    patch(p,"$('regionGPS').onclick=()=>{", "$('regionGPS').onclick=()=>{if($('regionUseGPSStart')?.disabled)stopPlanner();")
    patch(p,"p=>{rehearsalPoint=p;if(p){", "p=>{rehearsalPoint=p;if(p){if($('regionUseGPSStart')?.disabled)stopPlanner();")
    p=dest/'assets/offline-nav-ui.js'
    patch(p,"sessionStorage.setItem(O.HANDOFF,JSON.stringify(fresh));location.href='./';", "location.href=AndroidOfflineWorkspace.onlineURL(fresh);")
    # APK-only compact driving schematic; preserve the full route and the existing GPS safety gates.
    patch(dest/'offline-nav.html','<a href="./index.html">← Map</a>','<a href="./offline-area.html">← Map</a>')
    patch(dest/'offline-nav.html','<svg id="routePic"', '<section id="apkDrivingView" hidden aria-label="Offline heading-up route schematic"><div class="actions"><button id="apkFollowToggle" type="button" aria-pressed="true">Heading-up</button><small id="apkFollowStatus">Awaiting reliable moving GPS</small></div><svg id="apkFollowPic" viewBox="0 0 320 280" role="img" aria-label="Heading-up saved route schematic, not a street map" hidden><path id="apkFollowPath" fill="none" stroke="#246bdf" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/><path d="M160 216 L150 241 L160 236 L170 241 Z" fill="#174b9c" stroke="white" stroke-width="2"/></svg><small>Saved path only · no lane, traffic or junction imagery</small><div class="actions"><button id="apkMapPreview" type="button" hidden title="Stop GPS before changing views">Preview route on downloaded map</button></div></section><svg id="routePic"')
    patch(dest/'offline-nav.html','<div class="actions"><button id="gpsStart">Enable GPS</button><button id="gpsStop" disabled>Stop GPS</button><button id="routeClose">Close route</button></div>','')
    patch(dest/'offline-nav.html','<div id="routeCueDiagram"', '<div class="actions apk-primary-guidance"><button id="gpsStart">Enable GPS</button><button id="gpsStop" disabled>Stop GPS</button><button id="routeClose">Close route</button></div><div id="routeCueDiagram"')
    p=dest/'assets/offline-nav.css';p.write_text(p.read_text()+"\n#apkDrivingView{margin:8px 0;padding:8px;border:1px solid #c9d8e8;border-radius:12px}#apkDrivingView[hidden],#apkFollowPic[hidden],#routePic[hidden]{display:none!important}#apkFollowPic{display:block;width:100%;max-height:280px;background:#eef3f9;border-radius:8px}#apkFollowToggle{min-height:44px}#apkFollowToggle[aria-pressed=true]{background:#1769ef;color:white}#apkFollowStatus{align-self:center}.apk-primary-guidance{margin:8px 0}.apk-primary-guidance button{min-height:44px}\n")
    p=dest/'assets/offline-nav-ui.js'
    patch(p,'function stop(){clearMoving();', """let apkFollow=true;function apkResetView(){const panel=$('apkDrivingView');if(!panel)return;$('apkFollowPic').setAttribute('hidden','');$('apkFollowPath').removeAttribute('d');$('routePic').removeAttribute('hidden');$('apkFollowStatus').textContent=apkFollow?'Awaiting reliable moving GPS':'Full route overview';}function apkUpdateView(f,m){if(!apkFollow||active?.mode!=='drive'){apkResetView();return;}const v=AndroidOfflineWorkspace.drivingView(idx,m,f);if(!v){apkResetView();return;}$('apkFollowPath').setAttribute('d',v.points.map((p,i)=>(i?'L':'M')+p.join(' ')).join(' '));$('apkFollowPic').removeAttribute('hidden');$('routePic').setAttribute('hidden','');$('apkFollowStatus').textContent='GPS heading '+Math.round(v.heading)%360+'° · schematic';}if($('apkFollowToggle'))$('apkFollowToggle').onclick=()=>{apkFollow=!apkFollow;$('apkFollowToggle').setAttribute('aria-pressed',String(apkFollow));$('apkFollowToggle').textContent=apkFollow?'Heading-up':'Overview';apkResetView();};function stop(){apkResetView();$('apkMapPreview').disabled=false;clearMoving();""")
    patch(p,'active=r;resetParkingPlan();', "active=r;apkResetView();$('apkDrivingView').hidden=r.mode!=='drive';$('apkMapPreview').hidden=!AndroidOfflineWorkspace.mapPreviewURL(r);$('apkMapPreview').disabled=watch!==null;resetParkingPlan();")
    patch(p,'function unavailable(message,keepFix=false){', 'function unavailable(message,keepFix=false){apkResetView();')
    patch(p,"marker.setAttribute('visibility','visible');txt('gpsStatus'", "marker.setAttribute('visibility','visible');apkUpdateView(f,m);txt('gpsStatus'")
    patch(p,"txt('gpsStatus','Acquiring GPS…');watch=", "$('apkMapPreview').disabled=true;txt('gpsStatus','Acquiring GPS…');watch=")
    patch(p,"$('gpsStop').onclick=stop;", "$('apkMapPreview').onclick=()=>{if(watch!==null)return;const url=AndroidOfflineWorkspace.mapPreviewURL(active);if(url)location.href=url;};$('gpsStop').onclick=stop;")
    # Choose from installed voices without exposing a cloud speech option.
    patch(dest/'offline-nav.html','<label for="routeLanguage">','<details id="apkVoiceSettings"><summary>Guidance language &amp; voice</summary><label for="routeLanguage">')
    patch(dest/'offline-nav.html','</select></label><label><input id="routeVoice"', '</select></label><label for="apkVoiceChoice">On-device voice <select id="apkVoiceChoice"></select></label><button id="apkVoiceSample" type="button" disabled>Preview voice</button></details><label><input id="routeVoice"')
    p=dest/'assets/offline-nav-ui.js'
    patch(p,'const preferred={en:["en-MY","en-GB"],ms:["ms-MY"],zh:["zh-CN","zh-MY","zh-SG"]}[lang]||["en-GB"];const voices=synth.getVoices().filter(v=>v.localService===true&&String(v.lang).toLowerCase().split(/[-_]/)[0]===lang);const selected=preferred.map(code=>voices.find(v=>v.lang.toLowerCase()===code.toLowerCase())).find(Boolean)||voices[0];', "const selected=AndroidOfflineWorkspace.selectVoice(synth.getVoices(),lang,voicePreference(lang));")
    patch(p,"$('routeRepeat').onclick=()=>speak(currentSpeech);", """const voiceChoice=$('apkVoiceChoice'),voiceSample=$('apkVoiceSample');
    function voicePreference(lang){try{return localStorage.getItem('marauder-apk-voice-'+lang)||'';}catch{return '';}}
    function refreshVoiceChoice(){if(!voiceChoice)return;let voices=[];try{voices=AndroidOfflineWorkspace.localVoices(window.speechSynthesis?.getVoices()||[],guidanceLanguage);}catch{}
      const wanted=voicePreference(guidanceLanguage),saved=voices.some(v=>AndroidOfflineWorkspace.voiceKey(v)===wanted)?wanted:'';
      voiceChoice.replaceChildren(new Option(voices.length?'Automatic (on-device)':'No on-device voice installed',''),...voices.map(v=>new Option(v.name+' · '+v.lang,AndroidOfflineWorkspace.voiceKey(v))));
      voiceChoice.value=saved;voiceChoice.disabled=!voices.length||watch!==null;voiceSample.disabled=voiceChoice.disabled;
    }
    voiceChoice.onchange=()=>{try{const key='marauder-apk-voice-'+guidanceLanguage;if(voiceChoice.value)localStorage.setItem(key,voiceChoice.value);else localStorage.removeItem(key);}catch{}};
    voiceSample.onclick=()=>{if(watch!==null)return;const sample={en:'Offline voice guidance is ready.',ms:'Panduan suara luar talian sedia.',zh:'离线语音导航已准备就绪。'};speak(sample[guidanceLanguage],guidanceLanguage);};
    langControl.addEventListener('change',refreshVoiceChoice);window.speechSynthesis?.addEventListener?.('voiceschanged',refreshVoiceChoice);
    refreshVoiceChoice();$('routeRepeat').onclick=()=>speak(currentSpeech);""")
    patch(p,"watch=null;clearTimeout(stale);$('gpsStart').disabled=false;", "watch=null;refreshVoiceChoice();clearTimeout(stale);$('gpsStart').disabled=false;")
    patch(p,"$('apkMapPreview').disabled=true;txt('gpsStatus','Acquiring GPS…');watch=", "$('apkMapPreview').disabled=true;voiceChoice.disabled=true;voiceSample.disabled=true;window.speechSynthesis?.cancel();txt('gpsStatus','Acquiring GPS…');watch=")
    # Put the upcoming saved maneuver beside the instruction, only while useful.
    patch(dest/'offline-nav.html','<div id="routeCueDiagram" hidden aria-label="Upcoming saved route shape"></div>','')
    patch(dest/'offline-nav.html','<div class="actions apk-primary-guidance">','<div id="routeCueDiagram" class="apk-junction-preview" hidden aria-label="Upcoming saved route shape"></div><div class="actions apk-primary-guidance">')
    p=dest/'assets/offline-nav.css';p.write_text(p.read_text()+"\n.apk-junction-preview{margin:8px 0;padding:8px;border:1px solid #bdd5ee;border-radius:12px;background:#f3f8ff}.apk-junction-preview svg{display:block;width:min(100%,460px);height:auto;max-height:250px;margin:4px auto}.apk-junction-preview strong,.apk-junction-preview small{display:block}.apk-junction-preview small{color:#435977}\n")
    p=dest/'assets/offline-nav-ui.js'
    patch(p,"if(!cue||cue.distance>([", "if(!cue||!AndroidOfflineWorkspace.junctionPreviewAllowed(cue,active.mode)||cue.distance>([")
    patch(p,"diagram.append(pic,el('small','Saved route shape only · no verified lanes or road imagery'));","diagram.append(el('strong','Upcoming turn · saved route'),pic,el('small','Saved route shape only · no verified lanes or road imagery'));")
    # Refresh the preview distance without rebuilding the route shape; expire GPS from its source timestamp.
    patch(p,"if(cueKey===key&&!diagram.hidden)return;", "if(cueKey===key&&!diagram.hidden){const distance=diagram.querySelector('.apk-turn-distance');if(distance)distance.textContent=AndroidOfflineWorkspace.turnDistance(cue);return;}")
    patch(p,"diagram.append(el('strong','Upcoming turn · saved route'),pic,", "const distance=el('strong',AndroidOfflineWorkspace.turnDistance(cue));distance.className='apk-turn-distance';diagram.append(el('strong','Upcoming turn · saved route'),distance,pic,")
    patch(p,"if(!Number.isFinite(f.time)||f.time>Date.now()+2000||f.time<=lastFix)return;lastFix=f.time;clearTimeout(stale);stale=setTimeout(()=>{recovery?.lost();unavailable('GPS update expired. Progress paused.');showTunnelEstimate();},15000);", "const expiry=AndroidOfflineWorkspace.fixExpiryDelay(f);if(expiry===null||f.time<=lastFix)return;lastFix=f.time;clearTimeout(stale);stale=setTimeout(()=>{recovery?.lost();unavailable('GPS update expired. Progress paused.');showTunnelEstimate();},expiry);")
    p=dest/'assets/offline-nav.css';p.write_text(p.read_text()+"\n.apk-turn-distance{font-size:1.3rem;font-variant-numeric:tabular-nums;color:#174b9c}\n")
    # Android-only sequential download workflow. Amap remains an optional separate city download.
    patch(dest/'offline-area.html','<p id="regionInfo" role="status">Checking regional packages…</p>', '<p id="regionInfo" role="status">Checking regional packages…</p><button id="regionAmapNext" type="button" hidden disabled>Next: optional Amap city package</button><p id="regionAmapNote" hidden>Local sections saved. Amap city coverage and elevation downloads are separate.</p>')
    p=dest/'assets/region-pack-ui.js'
    patch(p,'function setBusy(v){busy=v;', "function setBusy(v){busy=v;if(v)$('regionAmapNext').disabled=true;")
    patch(p,'async function refreshSelection(){selected=', "const apkDownloadMode=new URLSearchParams(location.search).get('apkDownload')==='1';let localPackageComplete=false;function updateDownloadNext(){const b=$('regionAmapNext');b.hidden=!apkDownloadMode||!localPackageComplete;$('regionAmapNote').hidden=b.hidden;b.disabled=!apkDownloadMode||!AndroidOfflineWorkspace.downloadNext(localPackageComplete,busy,navigator.onLine===true);}window.addEventListener('online',updateDownloadNext);window.addEventListener('offline',updateDownloadNext);$('regionAmapNext').onclick=()=>{if(apkDownloadMode&&AndroidOfflineWorkspace.downloadNext(localPackageComplete,busy,navigator.onLine===true)&&!regionalViewer)location.href='./amap-download.html';else if(regionalViewer)status('Close the open map before opening Amap city downloads.');};async function refreshSelection(){localPackageComplete=false;updateDownloadNext();selected=")
    patch(p,'const p=selected,pr=await R.progress(p,store);','const p=selected,pr=await R.progress(p,store);localPackageComplete=pr.complete;updateDownloadNext();')
    # Prefer Android's validated network signal over WebView's adapter-only signal.
    ui="AndroidOfflineWorkspace.connected(navigator.onLine)"
    p=dest/'assets/region-pack-ui.js';src=p.read_text()
    p.write_text(src.replace("navigator.onLine===true",ui).replace("navigator.onLine!==false",ui).replace("navigator.onLine===false","!"+ui).replace("window.addEventListener('offline',updateDownloadNext);","window.addEventListener('offline',updateDownloadNext);window.addEventListener('marauder-native-connectivity',updateDownloadNext);"))
    p=dest/'assets/offline-nav-ui.js';src=p.read_text()
    p.write_text(src.replace("navigator.onLine!==false",ui).replace("navigator.onLine===false","!"+ui).replace("window.addEventListener('offline',connection);","window.addEventListener('offline',connection);window.addEventListener('marauder-native-connectivity',connection);"))
    # Android's offline destination selector is not an online map picker.
    p=dest/'assets/offline-area-picker.js'
    patch(p,"$('areaPickerOpen').onclick=async()=>{if(map)close();","$('areaPickerOpen').onclick=async()=>{if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)){$('areaPickerPanel').hidden=false;status('Online map selection requires verified internet in Download maps.');return;}if(map)close();")
    patch(p,"if(new URLSearchParams(location.search).get('select')==='1')$('areaPickerOpen').click();","window.addEventListener('marauder-native-connectivity',()=>{if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)&&map)close();});")
    patch(p,"await load();if(id!==epoch)return;","await load();if(id!==epoch)return;if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)){close();return;}")
    p=dest/'assets/custom-region-picker.js'
    patch(p,"async function openPicker(){if(map){close();}","async function openPicker(){if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)){$('customPicker').hidden=false;status('Online map selection requires verified internet in Download maps.');return;}if(map){close();}")
    patch(p,"await MapEngine.load();if(id!==epoch)return;","await MapEngine.load();if(id!==epoch)return;if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)){close();return;}")
    patch(p,"if(new URLSearchParams(location.search).get('custom')==='1')openPicker();","let autoOpened=false;window.addEventListener('marauder-native-connectivity',()=>{if(!AndroidOfflineWorkspace.onlinePickerAllowed(location.search)){if(map)close();return;}if(!autoOpened&&new URLSearchParams(location.search).get('custom')==='1'){autoOpened=true;openPicker();}});")
    # RC151: saved-route progress remains visible on the actual downloaded map.
    p=dest/'offline-area.html'
    patch(p,'<p aria-live="polite" id="regionTrackStatus" role="status">GPS off · reference route</p>', '<p aria-live="polite" id="regionTrackStatus" role="status">GPS off · reference route</p><div id="apkMapGuidance" hidden><strong id="apkMapCue"></strong><small id="apkMapRemaining"></small></div>')
    p=dest/'assets/regional-view.js'
    patch(p,'function resetTracking(){cancelReplacement();', "let apkGuidance=null;function updateMapGuidance(value){apkGuidance=value;const box=$('apkMapGuidance');if(box){box.hidden=!value;$('apkMapCue').textContent=value?.title||'';$('apkMapRemaining').textContent=value?.detail||'';}}function resetTracking(){updateMapGuidance(null);cancelReplacement();")
    patch(p,"if(t.state==='duplicate')return;latestFix=", "if(t.state==='duplicate')return;updateMapGuidance(AndroidOfflineWorkspace.mapGuidance(route,t,f,globalThis.OfflineNav));latestFix=")
    patch(p,"getView:()=>({center:center.slice(),span,bearing}),getRoute:()=>route", "getView:()=>({center:center.slice(),span,bearing}),getRoute:()=>route,getGuidance:()=>apkGuidance,prefer3D:initialRoute?.mode==='drive'")
    # Open the enhanced map for saved driving previews if the local engine exists. No automatic GPS.
    patch(p,"if(!closed&&!threeD&&!terrain&&!$('regionRouteTools')?.open)vectorPanel.start();", "if(!closed&&!$('regionRouteTools')?.open&&(initialRoute?.mode==='drive'||!threeD&&!terrain))vectorPanel.start();")
    # Explicit GPS start in the map preview enables vehicle following; stop/weak fixes clear the cue.
    patch(p,"gpsStatus('Acquiring GPS…');let first=true;", "gpsStatus('Acquiring GPS…');if(initialRoute?.mode==='drive'&&route===initialRoute)setFollow(true);let first=true;")
    # Preserve heading follow with the enhanced renderer as well as the Canvas view.
    patch(p,"if(follow&&threeD){bearing=globalThis.AndroidOfflineWorkspace.cameraBearing(bearing,gps);}", "if(follow&&(threeD||initialRoute?.mode==='drive')){bearing=globalThis.AndroidOfflineWorkspace.cameraBearing(bearing,gps);}")
    p=dest/'assets/regional-vector-panel.js'
    patch(p,'getView,getRoute,getRail,getHighlight,', 'getView,getRoute,getRail,getHighlight,getGuidance,prefer3D=false,')
    patch(p,"if(label)label.textContent=pos.status||'';}", "if(label)label.textContent=pos.status||'';const cue=panel?.querySelector('.apk-vector-cue'),v=getGuidance?.();if(cue){cue.hidden=!v;cue.querySelector('strong').textContent=v?.title||'';cue.querySelector('small').textContent=v?.detail||'';}}")
    patch(p,"surface.append(panel);if(shared){", "surface.append(panel);if(shared&&getGuidance){const cue=document.createElement('div');cue.className='apk-vector-cue';cue.hidden=true;cue.append(document.createElement('strong'),document.createElement('small'));panel.append(cue);}if(shared){")
    patch(p,"mounted=m;}catch(e){fail(e);}", "mounted=m;if(prefer3D&&getRoute()?.mode==='drive'){toggle.checked=true;toggle.onchange?.();}}catch(e){fail(e);}")
    p=dest/'assets/regional-shell.css';p.write_text(p.read_text()+"\n#apkMapGuidance:not([hidden]),.apk-vector-cue:not([hidden]){display:grid;gap:3px;padding:10px;background:#164b92;color:white;border-radius:10px;overflow-wrap:anywhere}.apk-vector-cue{position:absolute;top:8px;left:8px;right:64px;z-index:3;pointer-events:none}.apk-vector-cue small,#apkMapGuidance small{font-size:12px;color:#e1edff}.apk-vector-cue strong,#apkMapGuidance strong{font-size:16px}\n")
    # Combined workflow: expose the local terrain upgrade alongside optional Amap only after completion.
    p=dest/'offline-area.html'
    patch(p,'<button id="regionAmapNext" type="button" hidden disabled>', '<button id="apkTerrainNext" type="button" hidden disabled>Add local terrain detail</button><button id="regionAmapNext" type="button" hidden disabled>')
    p=dest/'assets/region-pack-ui.js'
    patch(p,"b.hidden=!apkDownloadMode||!localPackageComplete;", "b.hidden=!apkDownloadMode||!localPackageComplete;const t=$('apkTerrainNext');t.hidden=b.hidden||$('regionTerrainUpgrade').disabled;t.disabled=!AndroidOfflineWorkspace.downloadNext(localPackageComplete,busy,AndroidOfflineWorkspace.connected(navigator.onLine));")
    patch(p,"$('regionAmapNext').onclick=()=>", "$('apkTerrainNext').onclick=()=>{if(apkDownloadMode&&AndroidOfflineWorkspace.downloadNext(localPackageComplete,busy,AndroidOfflineWorkspace.connected(navigator.onLine))&&!regionalViewer)$('regionTerrainUpgrade').click();};$('regionAmapNext').onclick=()=>")
    patch(p,"$('regionRename').disabled=!p.custom||$('regionDelete').disabled;}", "$('regionRename').disabled=!p.custom||$('regionDelete').disabled;updateDownloadNext();}")
    patch(p,"if(v)$('regionAmapNext').disabled=true;", "if(v){$('regionAmapNext').disabled=true;$('apkTerrainNext').disabled=true;}")
    # RC152: never show the previous package's completed/next controls after a selection change.
    p=dest/'assets/region-pack-ui.js'
    patch(p,'let localPackageComplete=false;function updateDownloadNext()', 'let localPackageComplete=false,selectionEpoch=0;function updateDownloadNext()')
    patch(p,'async function refreshSelection(){localPackageComplete=false;', 'async function refreshSelection(){const selectionToken=++selectionEpoch;localPackageComplete=false;')
    patch(p,'const p=selected,pr=await R.progress(p,store);localPackageComplete=pr.complete;updateDownloadNext();for(const id', 'const p=selected,pr=await R.progress(p,store);if(selectionToken!==selectionEpoch)return;const metaPresent=await store.has(R.metaKey(p));if(selectionToken!==selectionEpoch)return;for(const id')
    patch(p,'$(id).disabled=busy||!(await store.has(R.metaKey(p)));', '$(id).disabled=busy||!metaPresent;')
    patch(p,"for(const c of p.chunks){if(await store.has(R.key(p,c)))$('regionChunk').append(new Option(c.name,c.id));}","for(const c of p.chunks){const present=await store.has(R.key(p,c));if(selectionToken!==selectionEpoch)return;if(present)$('regionChunk').append(new Option(c.name,c.id));}")
    patch(p,"$('regionDelete').disabled=!(await store.has(R.metaKey(p)));$('regionRename').disabled=!p.custom||$('regionDelete').disabled;updateDownloadNext();}", "$('regionDelete').disabled=!metaPresent;$('regionRename').disabled=!p.custom||$('regionDelete').disabled;localPackageComplete=pr.complete;updateDownloadNext();}")
    # RC152: expose the existing GPS follow control directly on the enhanced offline map.
    p=dest/'assets/regional-view.js'
    patch(p,"gpsLabel:()=>$('regionGPS').textContent,restoreView:", "gpsLabel:()=>$('regionGPS').textContent,getFollow:()=>follow,onFollow:()=>{if(watch===null)return;followControl.checked=!follow;followControl.onchange();schedule();},restoreView:")
    p=dest/'assets/regional-vector-panel.js'
    patch(p,'getGuidance,prefer3D=false,', 'getGuidance,prefer3D=false,getFollow,onFollow,')
    patch(p,"const label=panel?.querySelector('.regional-vector-gps-status');", "const follow=panel?.querySelector('.apk-vector-follow');if(follow){const enabled=gpsLabel?.()==='Stop GPS';follow.disabled=!enabled;follow.textContent=getFollow?.()?'Following GPS':'Follow GPS';follow.setAttribute('aria-pressed',String(!!getFollow?.()));}const label=panel?.querySelector('.regional-vector-gps-status');")
    patch(p,"panel.querySelector('.regional-vector-bar').append(btn,gpsStatus);", "panel.querySelector('.regional-vector-bar').append(btn,gpsStatus);if(onFollow){const follow=document.createElement('button');follow.type='button';follow.className='apk-vector-follow';follow.textContent='Follow GPS';follow.disabled=true;follow.setAttribute('aria-pressed','false');follow.onclick=()=>{onFollow();updatePosition();};panel.querySelector('.regional-vector-bar').append(follow);}")
    patch(p,"layersBar.classList.add('rc93-layers-collapsed');", "layersBar.classList.add('rc93-layers-collapsed');if(prefer3D)layersBar.classList.add('apk-driving-controls');")
    p=dest/'assets/regional-shell.css';p.write_text(p.read_text()+"\n#regionMapView .regional-vector-bar.rc93-layers-collapsed.apk-driving-controls>.apk-vector-follow,#regionMapView .regional-vector-bar.rc93-layers-collapsed.apk-driving-controls>.regional-vector-gps{display:inline-flex!important;align-items:center;min-height:44px}\n.apk-vector-follow{min-height:44px}.apk-vector-follow[aria-pressed=true]{background:#1768e5;color:white}.apk-vector-follow:disabled{opacity:.55}\n")
    # RC153: opt-in native comparison for small driving graphs. Primary JS route is never replaced.
    for name in ('native-graph-adapter.js','native-route-comparison.js'):
        shutil.copy2(ROOT/'android/workspace'/name,dest/'assets'/name)
    p=dest/'offline-area.html'
    patch(p,'<script src="./assets/android-offline-workspace.js"></script>', '<script src="./assets/android-offline-workspace.js"></script><script src="./assets/native-route-comparison.js"></script>')
    patch(p,'<p id="regionRouteEndpoints">', '<label><input id="apkNativeCompare" type="checkbox"/> Compare native route (experimental)</label><p id="apkNativeCompareStatus" aria-live="polite"></p><p id="regionRouteEndpoints">')
    p=dest/'assets/regional-route-worker.js'
    patch(p,"'regional-route.js');", "'regional-route.js','native-graph-adapter.js');")
    patch(p,'self.postMessage({ok:true,route:RegionalRoute.plan(areas,from,to,options)});', "const route=RegionalRoute.plan(areas,from,to,options);let nativeComparison=null;if(e.data.compareNative&&options?.mode!=='walk'){try{nativeComparison=NativeGraphAdapter.comparison(areas,from,to,options,route);}catch{}}self.postMessage({ok:true,route,nativeComparison});")
    p=dest/'assets/regional-view.js'
    patch(p,'function stopPlanner(){', "function stopPlanner(){globalThis.NativeRouteComparison?.cancel();if($('apkNativeCompareStatus'))$('apkNativeCompareStatus').textContent='';")
    patch(p,'const r=e.data.route;stopPlanner();removePreview();', "const r=e.data.route;stopPlanner();removePreview();const compareToken=routeJob;if($('apkNativeCompare')?.checked&&r.mode!=='walk'&&!preserve){const note=$('apkNativeCompareStatus');note.textContent='Comparing native route…';globalThis.NativeRouteComparison.compare(e.data.nativeComparison,result=>{if(!closed&&compareToken===routeJob&&$('apkNativeCompare')?.checked&&route===r)note.textContent=result;});}")
    # compare callback may be synchronous on missing channel; defer until route assignment is done.
    patch(p,'globalThis.NativeRouteComparison.compare(e.data.nativeComparison,result=>{', 'queueMicrotask(()=>{if(closed||compareToken!==routeJob||!$(\'apkNativeCompare\')?.checked)return;globalThis.NativeRouteComparison.compare(e.data.nativeComparison,result=>{')
    patch(p,'note.textContent=result;});}', 'note.textContent=result;});});}')
    patch(p,'worker.postMessage({areas,from:requestedFrom,to:requestedTo,options});', "worker.postMessage({areas,from:requestedFrom,to:requestedTo,options,compareNative:!preserve&&$('apkNativeCompare')?.checked===true});")
    patch(p,"if(routeCalculate){$('regionRouteTools')", "if(routeCalculate){$('apkNativeCompare').onchange=()=>{globalThis.NativeRouteComparison.cancel();$('apkNativeCompareStatus').textContent='';};$('regionRouteTools')")
    # RC155: expire old GPS guidance on foreground return, even if WebView timers were suspended.
    p=dest/'assets/regional-view.js'
    patch(p,'let rehearsalPoint=null;', "function recheckForegroundGPS(){if(closed||document.hidden||watch===null)return;if(!AndroidOfflineWorkspace.mapFixFresh(gps)){gps=null;clearTimeout(fixTimer);resetTracking();recovery?.lost();gpsStatus('Waiting for fresh GPS after returning to map');schedule();}}document.addEventListener('visibilitychange',recheckForegroundGPS);window.addEventListener('marauder-native-resume',recheckForegroundGPS);let rehearsalPoint=null;")
    patch(p,'closed=true;if(el.querySelector', "closed=true;document.removeEventListener('visibilitychange',recheckForegroundGPS);window.removeEventListener('marauder-native-resume',recheckForegroundGPS);if(el.querySelector")
    # RC156: share a local-only spoken cue and the voice toggle across the two offline renderers.
    p=dest/'offline-area.html'
    patch(p,'<div id="apkMapGuidance" hidden>', '<button id="apkMapVoice" type="button" aria-pressed="false">Voice off</button><div id="apkMapGuidance" hidden>')
    p=dest/'assets/regional-view.js'
    patch(p,'let apkGuidance=null;function updateMapGuidance(value){', """let apkVoiceEnabled=false,apkGuidance=null;const apkVoiceGate=AndroidOfflineWorkspace.mapVoiceGate(),apkVoiceButton=$('apkMapVoice');function apkCancelSpeech(){try{window.speechSynthesis?.cancel();}catch{}}function apkToggleVoice(){if(closed)return;apkVoiceEnabled=!apkVoiceEnabled;if(apkVoiceEnabled){try{const v=AndroidOfflineWorkspace.selectVoice(window.speechSynthesis?.getVoices()||[],'en');if(!v){apkVoiceEnabled=false;gpsStatus('No installed English offline voice.');}}catch{apkVoiceEnabled=false;}}else apkCancelSpeech();apkVoiceButton.textContent=apkVoiceEnabled?'Voice on':'Voice off';apkVoiceButton.setAttribute('aria-pressed',String(apkVoiceEnabled));schedule();}apkVoiceButton.textContent='Voice off';apkVoiceButton.setAttribute('aria-pressed','false');apkVoiceButton.onclick=apkToggleVoice;window.addEventListener('marauder-native-pause',apkCancelSpeech);function updateMapGuidance(value){if(!value)apkCancelSpeech();if(apkVoiceEnabled&&value&&!document.hidden){try{const synth=window.speechSynthesis;let wanted='';try{wanted=localStorage.getItem('marauder-apk-voice-en')||'';}catch{}const voice=AndroidOfflineWorkspace.selectVoice(synth?.getVoices()||[],'en',wanted);if(voice){const spoken=apkVoiceGate.next(route,value);if(spoken){const u=new SpeechSynthesisUtterance(spoken);u.voice=voice;u.lang=voice.lang;synth.cancel();synth.speak(u);}}}catch{}}""")
    patch(p,'getFollow:()=>follow,onFollow:', 'getFollow:()=>follow,getVoice:()=>apkVoiceEnabled,onVoice:apkToggleVoice,onFollow:')
    patch(p,"function recheckForegroundGPS(){if(closed||document.hidden||watch===null)return;", "function recheckForegroundGPS(){if(document.hidden){apkCancelSpeech();return;}if(closed||watch===null)return;")
    patch(p,"window.removeEventListener('marauder-native-resume',recheckForegroundGPS);", "window.removeEventListener('marauder-native-resume',recheckForegroundGPS);window.removeEventListener('marauder-native-pause',apkCancelSpeech);apkVoiceButton.onclick=null;")
    p=dest/'assets/regional-vector-panel.js'
    patch(p,'getFollow,onFollow,', 'getFollow,onFollow,getVoice,onVoice,')
    patch(p,"const follow=panel?.querySelector('.apk-vector-follow');", "const voice=panel?.querySelector('.apk-vector-voice');if(voice){voice.textContent=getVoice?.()?'Voice on':'Voice off';voice.setAttribute('aria-pressed',String(!!getVoice?.()));}const follow=panel?.querySelector('.apk-vector-follow');")
    patch(p,"const layersBar=panel.querySelector('.regional-vector-bar');", "if(shared&&onVoice&&prefer3D){const voice=document.createElement('button');voice.type='button';voice.className='apk-vector-voice';voice.textContent=getVoice?.()?'Voice on':'Voice off';voice.setAttribute('aria-pressed',String(!!getVoice?.()));voice.onclick=()=>{onVoice();updatePosition();};panel.querySelector('.regional-vector-bar').append(voice);}const layersBar=panel.querySelector('.regional-vector-bar');")
    p=dest/'assets/regional-shell.css';p.write_text(p.read_text()+"\n#regionMapView .regional-vector-bar.rc93-layers-collapsed.apk-driving-controls>.apk-vector-voice{display:inline-flex!important;align-items:center;min-height:44px}.apk-vector-voice[aria-pressed=true],#apkMapVoice[aria-pressed=true]{background:#1768e5;color:white}#apkMapVoice{min-height:44px}\n")
    # Display verified local completion without claiming city or DEM coverage.
    p=dest/'assets/region-pack-ui.js'
    patch(p,"$('regionAmapNote').hidden=b.hidden;", "$('regionAmapNote').hidden=b.hidden;$('regionAmapNote').textContent='Local sections saved · elevation and Amap city downloads are separate optional steps.';")
    patch(p,"localPackageComplete=pr.complete;updateDownloadNext();}", "localPackageComplete=pr.complete;updateDownloadNext();if(apkDownloadMode&&pr.complete)$('regionAmapNote').textContent=pr.done+'/'+pr.total+' local sections saved. Local terrain detail and Amap city coverage are not verified; choose optional downloads if needed.';}")
    # RC157: stop foreground-only guidance when the app is paused. Keep saved routes, not GPS state.
    p=dest/'assets/regional-view.js'
    patch(p,"function recheckForegroundGPS(){if(document.hidden){apkCancelSpeech();return;}", "function recheckForegroundGPS(){if(document.hidden){apkSuspendMap();return;}")
    patch(p,"let rehearsalPoint=null;", """let apkMapPaused=false;function apkSuspendMap(){if(closed)return;apkCancelSpeech();const wasTracking=watch!==null;const wasPlanning=routeBusy||$('regionUseGPSStart')?.disabled;if(wasTracking){gpsEpoch++;navigator.geolocation?.clearWatch(watch);watch=null;gps=null;clearTimeout(fixTimer);setFollow(false);resetTracking();recovery?.lost();apkVoiceGate.reset();$('regionGPS').textContent='Show GPS';gpsStatus('GPS paused · restart when safely stopped');schedule();}if(wasPlanning){stopPlanner();routeStatus.textContent='Planning paused · review and retry when safely stopped.';}}function apkNativePause(){apkMapPaused=true;apkSuspendMap();}function apkNativeResume(){apkMapPaused=false;recheckForegroundGPS();}window.addEventListener('marauder-native-pause',apkNativePause);window.addEventListener('marauder-native-resume',apkNativeResume);let rehearsalPoint=null;""")
    patch(p,"$('regionGPS').onclick=()=>{if($('regionUseGPSStart')", "$('regionGPS').onclick=()=>{if(apkMapPaused||document.hidden)return;if($('regionUseGPSStart')")
    patch(p,"if(closed||watch!==null||routeBusy||rehearsalPoint||railPreview)", "if(closed||apkMapPaused||document.hidden||watch!==null||routeBusy||rehearsalPoint||railPreview)")
    patch(p,"const alive=()=>!closed&&watch===null", "const alive=()=>!closed&&!apkMapPaused&&!document.hidden&&watch===null")
    patch(p,"window.removeEventListener('marauder-native-pause',apkCancelSpeech);", "window.removeEventListener('marauder-native-pause',apkCancelSpeech);window.removeEventListener('marauder-native-pause',apkNativePause);window.removeEventListener('marauder-native-resume',apkNativeResume);")
    p=dest/'assets/offline-nav-ui.js'
    patch(p,"$('gpsStart').onclick=()=>{if(!active", "$('gpsStart').onclick=()=>{if(apkNavPaused||document.hidden)return;if(!active")
    patch(p,"function speak(t,lang=speechLanguage){", "function speak(t,lang=speechLanguage){if(apkNavPaused||document.hidden)return false;")
    patch(p,"window.addEventListener('pagehide',stop);", """let apkNavPaused=false;function apkSuspendNav(){try{window.speechSynthesis?.cancel();}catch{}if(watch!==null){stop();txt('gpsStatus','GPS paused · restart when safely stopped');}}window.addEventListener('marauder-native-pause',()=>{apkNavPaused=true;apkSuspendNav();});window.addEventListener('marauder-native-resume',()=>{apkNavPaused=false;});document.addEventListener('visibilitychange',()=>{if(document.hidden)apkSuspendNav();});window.addEventListener('pagehide',stop);""")
    # Keep only an opaque saved route reference in the current history entry for Android recreation.
    patch(p,"active=r;apkResetView();", "active=r;apkReviewReference(r);apkResetView();")
    patch(p,"function close(){stop();", "function apkReviewReference(r){try{const hash=AndroidOfflineWorkspace.reviewHash(r,parkingMode);history.replaceState(null,'',location.pathname+hash);}catch{}}function close(){stop();apkReviewReference(null);")
    # Do not substitute a different recent journey if an explicitly selected saved route is missing.
    patch(p,"if(!r&&!AndroidOfflineWorkspace.connected(navigator.onLine))", "if(!r&&!location.hash&&!AndroidOfflineWorkspace.connected(navigator.onLine))")
    patch(p,"const explicit=!!r;let savedCheckpoint=null;if(!r&&!embedded&&!location.hash.startsWith('#parking'))", "const explicit=!!r,requestedReview=/^#(?:open|parking)=/.test(location.hash);let savedCheckpoint=null;if(!r&&!requestedReview&&!embedded&&!location.hash.startsWith('#parking'))")
    patch(p,"history.replaceState(null,'',location.pathname+location.search);", "apkReviewReference(r);")
    # RC158: direct destination-only review from the integrated saved driving map.
    p=dest/'offline-area.html'
    patch(p,'<button id="apkMapVoice"', '<button id="apkOnlineReview" type="button" hidden disabled>Online planner</button><button id="apkMapVoice"')
    p=dest/'assets/regional-view.js'
    patch(p,'function schedule(){if(!frame)', 'function schedule(){apkUpdateOnlineReview();if(!frame)')
    patch(p,"$('regionMapClose').onclick=close;", """const apkOnlineButton=$('apkOnlineReview');function apkSelectedReview(recheck=false){if(closed||routeBusy||watch!==null||rehearsalPoint||railPreview||!route?.id)return null;try{const saved=recheck?OfflineNav.handoffRoute(localStorage,'#open='+route.id):savedRoutes.find(r=>r.id===route.id);return AndroidOfflineWorkspace.savedOnlineReview(route,saved);}catch{return null;}}function apkOnlineState(){const eligible=!!apkSelectedReview();return {visible:eligible,enabled:eligible&&!apkMapPaused&&!document.hidden&&AndroidOfflineWorkspace.onlineReviewAvailable()};}function apkUpdateOnlineReview(){const button=$('apkOnlineReview');if(!button)return;const state=apkOnlineState();button.hidden=!state.visible;button.disabled=!state.enabled;button.title=state.enabled?'Review saved destination in online planner while safely stopped':'Stop GPS and reconnect before transferring';}function apkOpenOnlineReview(){const state=apkOnlineState();if(!state.enabled)return;const url=apkSelectedReview(true);if(!url){gpsStatus('Saved route changed or was removed. Select it again.');refreshSavedRoutes();apkUpdateOnlineReview();return;}location.href=url;}apkOnlineButton.onclick=apkOpenOnlineReview;window.addEventListener('marauder-native-connectivity',apkRefreshOnline);window.addEventListener('marauder-native-resume',apkRefreshOnline);window.addEventListener('marauder-native-pause',apkRefreshOnline);document.addEventListener('visibilitychange',apkRefreshOnline);function apkRefreshOnline(){apkUpdateOnlineReview();vectorPanel?.updatePosition();}apkUpdateOnlineReview();$('regionMapClose').onclick=close;""")
    patch(p,"window.removeEventListener('marauder-native-resume',apkNativeResume);", "window.removeEventListener('marauder-native-resume',apkNativeResume);window.removeEventListener('marauder-native-connectivity',apkRefreshOnline);window.removeEventListener('marauder-native-resume',apkRefreshOnline);window.removeEventListener('marauder-native-pause',apkRefreshOnline);document.removeEventListener('visibilitychange',apkRefreshOnline);$('apkOnlineReview').onclick=null;")
    patch(p,'getVoice:()=>apkVoiceEnabled,', 'getOnlineReview:apkOnlineState,onOnlineReview:apkOpenOnlineReview,getVoice:()=>apkVoiceEnabled,')
    p=dest/'assets/regional-vector-panel.js'
    patch(p,'getFollow,onFollow,', 'getFollow,onFollow,getOnlineReview,onOnlineReview,')
    patch(p,"const voice=panel?.querySelector('.apk-vector-voice');", "const online=panel?.querySelector('.apk-vector-online');if(online){const state=getOnlineReview?.();online.hidden=!state?.visible;online.disabled=!state?.enabled;}const voice=panel?.querySelector('.apk-vector-voice');")
    patch(p,"const layersBar=panel.querySelector('.regional-vector-bar');", "if(shared&&onOnlineReview){const online=document.createElement('button');online.type='button';online.className='apk-vector-online';online.textContent='Online planner';online.hidden=true;online.disabled=true;online.onclick=()=>onOnlineReview();panel.querySelector('.regional-vector-bar').append(online);}const layersBar=panel.querySelector('.regional-vector-bar');")
    p=dest/'assets/regional-shell.css';p.write_text(p.read_text()+"\n#regionMapView .regional-vector-bar.rc93-layers-collapsed>.apk-vector-online:not([hidden]){display:inline-flex!important;align-items:center;min-height:44px}.apk-vector-online[hidden],#apkOnlineReview[hidden]{display:none!important}.apk-vector-online:disabled,#apkOnlineReview:disabled{opacity:.55}#apkOnlineReview{min-height:44px}\n")
    # RC159: optional downloads require a current package snapshot and validated connectivity.
    p=dest/'assets/region-pack-ui.js'
    old=p.read_text();a=old.index('let localPackageComplete=false,selectionEpoch=0;');b=old.index('async function refreshSelection(){',a)
    old=old[:a]+"""let localPackageComplete=false,selectionEpoch=0,downloadRecord=null,downloadPaused=false,downloadReviewBusy=false;
function downloadState(){return AndroidOfflineWorkspace.downloadReviewState(downloadRecord,$('regionSelect').value,{busy:busy||downloadReviewBusy,viewerOpen:!!regionalViewer,paused:downloadPaused||document.hidden,online:AndroidOfflineWorkspace.onlineReviewAvailable(),downloadMode:apkDownloadMode});}
function updateDownloadNext(){const s=downloadState(),b=$('regionAmapNext'),t=$('apkTerrainNext'),note=$('regionAmapNote');b.hidden=!s.complete;b.disabled=!s.enabled;t.hidden=!s.terrain;t.disabled=!s.enabled||$('regionTerrainUpgrade').disabled;note.hidden=!s.complete;if(s.complete)note.textContent=downloadRecord.done+'/'+downloadRecord.total+' local sections present. Elevation and Amap city coverage are separate optional downloads.';}
for(const event of ['online','offline','marauder-native-connectivity'])window.addEventListener(event,updateDownloadNext);
window.addEventListener('marauder-native-pause',()=>{downloadPaused=true;updateDownloadNext();});window.addEventListener('marauder-native-resume',()=>{downloadPaused=false;updateDownloadNext();});document.addEventListener('visibilitychange',updateDownloadNext);
$('apkTerrainNext').onclick=()=>{if(downloadState().enabled&&downloadState().terrain&&!$('regionTerrainUpgrade').disabled)$('regionTerrainUpgrade').click();};
$('regionAmapNext').onclick=async()=>{if(!downloadState().enabled||!selected)return;const pack=selected,record=downloadRecord,epoch=selectionEpoch;downloadReviewBusy=true;updateDownloadNext();try{const meta=await store.has(R.metaKey(pack)),pr=await R.progress(pack,store);if(epoch!==selectionEpoch||downloadRecord!==record||selected!==pack||busy||regionalViewer||downloadPaused||document.hidden||!AndroidOfflineWorkspace.onlineReviewAvailable()||$('regionSelect').value!==record.id)return;if(!meta||!pr.complete){downloadRecord=null;localPackageComplete=false;status('Saved package changed. Refresh or repair the local map before opening Amap downloads.');return;}location.href='./amap-download.html';}catch{status('Could not recheck the saved package. Retry after checking storage.');}finally{downloadReviewBusy=false;updateDownloadNext();}};
"""+old[b:];p.write_text(old)
    patch(p,'const selectionToken=++selectionEpoch;localPackageComplete=false;','const selectionToken=++selectionEpoch;downloadRecord=null;localPackageComplete=false;')
    patch(p,'function setBusy(v){busy=v;if(v){','function setBusy(v){busy=v;if(v){downloadRecord=null;localPackageComplete=false;updateDownloadNext();')
    patch(p,"localPackageComplete=pr.complete;updateDownloadNext();if(apkDownloadMode&&pr.complete)$('regionAmapNote').textContent=pr.done+'/'+pr.total+' local sections saved. Local terrain detail and Amap city coverage are not verified; choose optional downloads if needed.';", "localPackageComplete=metaPresent&&pr.complete;downloadRecord={id:ident(p),meta:metaPresent,done:pr.done,total:pr.total,custom:!!p.custom};updateDownloadNext();")
    # Refresh optional buttons when the viewer closes, including graphics fallback paths.
    patch(p,'onClose:()=>{regionalViewer=null;if(!leaving)remember(null)}','onClose:()=>{regionalViewer=null;if(!leaving)remember(null);updateDownloadNext();}')
    # RC160: both provider upgrade paths verify the same current package with a deadline.
    p=dest/'assets/region-pack-ui.js'
    old=p.read_text();a=old.index("$('apkTerrainNext').onclick=()=>{if(downloadState().enabled");b=old.index('async function refreshSelection(){',a)
    old=old[:a]+"""let downloadContext=0;
for(const e of ['online','offline','marauder-native-connectivity','marauder-native-pause','marauder-native-resume'])window.addEventListener(e,()=>{downloadContext++;});
document.addEventListener('visibilitychange',()=>{downloadContext++;});
async function reviewOptional(kind){if(!downloadState().enabled||!selected||kind==='terrain'&&(!downloadState().terrain||$('regionTerrainUpgrade').disabled))return;
 const pack=selected,record=downloadRecord,epoch=selectionEpoch,context=downloadContext;downloadReviewBusy=true;updateDownloadNext();
 try{const result=await AndroidOfflineWorkspace.verifyDownload(pack,{has:p=>store.has(R.metaKey(p)),progress:p=>R.progress(p,store)});
 if(epoch!==selectionEpoch||context!==downloadContext||downloadRecord!==record||selected!==pack||busy||regionalViewer||downloadPaused||document.hidden||!AndroidOfflineWorkspace.onlineReviewAvailable()||$('regionSelect').value!==record.id)return;
 if(result==='changed'){downloadRecord=null;localPackageComplete=false;status('Saved package changed. Refresh or repair the local map before opening optional downloads.');return;}
 if(result!=='ready'){status('Could not recheck the saved package. Retry after checking storage.');return;}
 if(kind==='terrain'){if(!$('regionTerrainUpgrade').disabled)$('regionTerrainUpgrade').click();}else location.href='./amap-download.html';
 }finally{downloadReviewBusy=false;updateDownloadNext();}}
$('apkTerrainNext').onclick=()=>reviewOptional('terrain');$('regionAmapNext').onclick=()=>reviewOptional('amap');
"""+old[b:];p.write_text(old)
    p=dest/'assets/regional-view.js'
    patch(p,"if(initialRoute?.mode==='drive'&&route===initialRoute)setFollow(true);", "if(route?.mode==='drive')setFollow(true);")
    patch(p,"if(follow&&(threeD||initialRoute?.mode==='drive'))", "if(follow&&(threeD||route?.mode==='drive'))")
    patch(p,"function apkSuspendMap(){if(closed)return;apkCancelSpeech();", "function apkSuspendMap(){if(closed)return;apkCancelSpeech();globalThis.NativeRouteComparison?.cancel();const comparison=$('apkNativeCompareStatus');if(comparison?.textContent==='Comparing native route…')comparison.textContent='Comparison paused · recalculate to compare again.';")
    # RC162: audit resumed downloads, never delete the old bytes before a verified replacement.
    p=dest/'assets/region-pack.js'
    patch(p,'const old=await progress(p,store);if(estimate)', "const report=await audit(p,store,hash,(done,total)=>onAudit(done,total),signal);const needs=new Set([...report.missing,...report.damaged]);const old={done:report.healthy,bytes:p.chunks.reduce((n,c)=>n+(needs.has(c.id)?0:c.bytes),0),total:p.chunks.length,complete:needs.size===0};checkPaused(signal);if(estimate)")
    patch(p,'estimate,hash=sha,reuse})','estimate,hash=sha,reuse,onAudit=()=>{}})')
    patch(p,'if(hashes.has(c.sha256)||await store.has(key(p,c))||await store.hasShared(c.sha256))continue;', "if(hashes.has(c.sha256)||!needs.has(c.id))continue;checkPaused(signal);if(store.getShared){try{const raw=await store.getShared(c.sha256);if(raw){await checked(raw,c,hash);continue;}}catch{}}")
    patch(p,'await store.put(metaKey(p),p);onProgress(old);','checkPaused(signal);await store.put(metaKey(p),p);onProgress(old);')
    patch(p,'if(await store.has(k))continue;if(reuse||store.getShared)', 'if(!needs.has(c.id))continue;if(reuse||store.getShared)')
    patch(p,"let raw;try{raw=(await store.getShared?.(c.sha256))||(await reuse?.(c));}catch{}if(raw){let valid=false;try{await checked(raw,c,hash);valid=true}catch{}if(valid){", "let raw;for(const candidate of [store.getShared?()=>store.getShared(c.sha256):null,reuse?()=>reuse(c):null]){if(!candidate)continue;checkPaused(signal);try{const value=await candidate();if(value){await checked(value,c,hash);raw=value;break;}}catch{}}if(raw){")
    patch(p,'complete:done===p.chunks.length});continue;}}}const controller=', 'complete:done===p.chunks.length});continue;}}const controller=')
    # The manifest is already validated by audit; avoid rescanning every section manifest.
    patch(p,'else try{await open(p,c,store,hash);}catch{damaged.push(c.id);}', 'else try{await checked(await store.get(key(p,c)),c,hash);}catch{damaged.push(c.id);}')
    p=dest/'assets/region-pack-ui.js'
    patch(p,'signal:active.signal,estimate:navigator.storage?.estimate?', "signal:active.signal,onAudit:(n,t)=>{status('Checking existing sections '+n+'/'+t+'…');if(p.custom&&showCustom)customStatus('Checking existing sections '+n+'/'+t+'…');},estimate:navigator.storage?.estimate?")
    # RC163: avoid drawing the covered Canvas, retain the vector route/GPS updates,
    # and redraw immediately on every renderer fallback (including context loss).
    p=dest/'assets/regional-view.js'
    patch(p,'let vectorPanel=null,railPreview=null,railAlignment=null;', 'let apkReady=false,vectorPanel=null,railPreview=null,railAlignment=null;')
    patch(p,'function schedule(){apkUpdateOnlineReview();if(!frame)', 'function schedule(){if(apkReady&&!closed)apkUpdateOnlineReview();if(!frame)')
    patch(p,"apkUpdateOnlineReview();$('regionMapClose').onclick=close;", "apkReady=true;apkUpdateOnlineReview();$('regionMapClose').onclick=close;")
    patch(p,'frame=0;draw();vectorPanel?.updateRoute();vectorPanel?.updatePosition()', 'frame=0;if(closed||document.hidden)return;if(!vectorPanel?.isActive())draw();vectorPanel?.updateRoute();vectorPanel?.updatePosition()')
    patch(p,'restoreView:(p,v)=>', 'onStandardView:schedule,restoreView:(p,v)=>')
    patch(p,"function apkNativeResume(){apkMapPaused=false;recheckForegroundGPS();}", "function apkNativeResume(){apkMapPaused=false;recheckForegroundGPS();schedule();}")
    patch(p,"document.addEventListener('visibilitychange',recheckForegroundGPS);", "function apkVisibleMap(){recheckForegroundGPS();if(!document.hidden)schedule();}document.addEventListener('visibilitychange',apkVisibleMap);")
    patch(p,"document.removeEventListener('visibilitychange',recheckForegroundGPS);", "document.removeEventListener('visibilitychange',apkVisibleMap);")
    p=dest/'assets/regional-vector-panel.js'
    patch(p,'getFollow,onFollow,','getFollow,onFollow,onStandardView,')
    patch(p,"caption.textContent=message;}","caption.textContent=message;if(wasActive&&!closed)onStandardView?.();}")
    patch(p,'updateRoute,updatePosition,syncView,getView()', 'updateRoute,updatePosition,syncView,isActive:()=>active&&!!map,getView()')
    # Reference identity is sufficient for the immutable search result arrays;
    # do not reserialize large street highlights on each GPS update.
    patch(p,"let lastRoute,lastRail,lastAlignment,highlightSig='';", "let lastRoute,lastRail,lastAlignment,lastHighlight,highlightSig='';")
    patch(p,"const selected=R.geojson(getHighlight?.()||[]),sigHighlight=JSON.stringify(selected);if(sigHighlight!==highlightSig){map.getSource('selected-street')?.setData(selected);highlightSig=sigHighlight;}", "const currentHighlight=getHighlight?.();if(currentHighlight!==lastHighlight||!highlightSig){lastHighlight=currentHighlight;const selected=R.geojson(currentHighlight||[]),sigHighlight=JSON.stringify(selected);if(sigHighlight!==highlightSig){map.getSource('selected-street')?.setData(selected);highlightSig=sigHighlight;}}")
    patch(p,"positionSig='';highlightSig='';if(wasActive)","positionSig='';highlightSig='';lastHighlight=undefined;if(wasActive)")
    p=dest/'offline-area.html'
    patch(p,'<label><input id="apkNativeCompare" type="checkbox"/> Compare native route (experimental)</label><p id="apkNativeCompareStatus" aria-live="polite"></p>', '<details class="apk-route-diagnostics"><summary>Routing diagnostics</summary><label><input id="apkNativeCompare" type="checkbox"/> Compare native route (experimental)</label><p id="apkNativeCompareStatus" aria-live="polite"></p></details>')
    p=dest/'assets/regional-shell.css';p.write_text(p.read_text()+"\n.apk-route-diagnostics{margin-block:6px}.apk-route-diagnostics summary{cursor:pointer;min-height:44px;display:flex;align-items:center;gap:6px}.apk-route-diagnostics summary::before{content:'›'}.apk-route-diagnostics[open] summary::before{content:'⌄'}\n")
    # Disable CDN script fallback in packaged pages; MapLibre must be bundled for 3D.
    p=dest/'assets/maplibre-loader.js';patch(p,"return attempt(base,false);", "throw Error('Bundled MapLibre engine unavailable. Use standard offline map.');")
    stage_home(dest)
    print('Staged APK offline pages and Android map home:',len(PAGES),'vector installed:',vector_installed)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=pathlib.Path,default=ROOT/'android/app/build/generated/offlineAssets');p.add_argument('--allow-missing-vector',action='store_true');a=p.parse_args();stage(a.out,a.allow_missing_vector)
