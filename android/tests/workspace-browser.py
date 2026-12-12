from pathlib import Path
from playwright.sync_api import sync_playwright, Error
from urllib.parse import urlparse
import hashlib,json,sys,mimetypes
root=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
base='https://appassets.androidplatform.net/maps/'
assets=root/'android/app/build/generated/offlineAssets/workspace'
raw=json.dumps({'mapDetailVersion':2,'elements':[{'type':'way','id':123,'nodes':[1,2],'tags':{'highway':'primary','name':'Synthetic road'},'geometry':[{'lon':101.7,'lat':3.1},{'lon':101.701,'lat':3.101}]}]},separators=(',',':')).encode()
c={'id':'s1','name':'Synthetic section','center':[101.7,3.1],'size':4000,'detail':'detail','mapDetailVersion':2,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
pack={'id':'sample','name':'Synthetic fixture','sourceDate':'2026-12-01','revision':'a'*64,'bytes':len(raw),'chunks':[c]}
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);ctx=browser.new_context(viewport={'width':390,'height':844},service_workers='block');page=ctx.new_page();page.set_default_timeout(8000);errors=[];external=[];page.on('pageerror',lambda e:errors.append(str(e)))
    def serve(route):
        url=urlparse(route.request.url)
        if url.scheme!='https' or url.hostname!='appassets.androidplatform.net' or not url.path.startswith('/maps/'):
            external.append(route.request.url);route.abort();return
        p=assets/url.path[len('/maps/'):];kind='application/javascript' if p.suffix in ('.js','.mjs') else mimetypes.guess_type(p.name)[0] or 'application/octet-stream'
        if not p.is_file():route.fulfill(status=404,body='');return
        route.fulfill(status=200,content_type=kind,body=p.read_bytes())
    ctx.route('**/*',serve)
    page.add_init_script("""Object.defineProperty(navigator,'onLine',{get:()=>false});window.gpsStarts=0;window.gpsStops=0;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(ok){gpsStarts++;window.gpsWatch=ok;return 12},clearWatch(){gpsStops++;window.gpsWatch=null}}});""")
    page.add_init_script("""window.voiceSpoken=[];Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text}}});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{name:'Local English MY',lang:'en-MY',voiceURI:'my',localService:true},{name:'Local English UK',lang:'en-GB',voiceURI:'uk',localService:true},{name:'Local Mandarin',lang:'zh-CN',voiceURI:'zh',localService:true},{name:'Remote English',lang:'en-MY',voiceURI:'remote',localService:false}],cancel(){},addEventListener(){},speak(u){window.voiceSpoken.push([u.voice.voiceURI,u.lang,u.volume,u.text])}}});""")
    try:
        page.goto(base+'offline-area.html?select=1&lat=3.1&lon=101.7',wait_until='domcontentloaded')
    except Error as exc:
        if 'ERR_BLOCKED_BY_ADMINISTRATOR' not in str(exc):raise
        print('BLOCKED: browser policy prohibits the Android test origin. Full-origin storage test not executed; rerun on an authorised local browser.',file=sys.stderr)
        browser.close()
        sys.exit(77)
    page.get_by_text('No verified saved road section at destination.',exact=False).wait_for()
    assert page.locator('#areaPickerPanel').is_hidden(), 'offline destination must not auto-open an online picker'
    page.evaluate('AndroidOfflineWorkspace.reportConnection(true)')
    assert page.locator('#areaPickerPanel').is_hidden(), 'a reconnect must not open an online picker for a saved destination'

    assert page.evaluate('verifyCurrentOfflineShell()') is True
    # Seed the real app-origin IndexedDB with a verified synthetic regional section.
    page.evaluate('''async ({pack,raw})=>{const db=await new Promise((resolve,reject)=>{const r=indexedDB.open('marauder-regional-packs',1);r.onsuccess=()=>resolve(r.result);r.onerror=reject;});await new Promise((resolve,reject)=>{const t=db.transaction('packs','readwrite'),s=t.objectStore('packs');s.put(pack,RegionPack.metaKey(pack));s.put(new TextEncoder().encode(raw),RegionPack.key(pack,pack.chunks[0]));t.oncomplete=resolve;t.onerror=reject;});db.close();}''',{'pack':pack,'raw':raw.decode()})
    page.reload(wait_until='domcontentloaded');page.get_by_text('Saved road section verified near destination.',exact=False).wait_for();assert page.locator('#regionSelect').input_value()=='sample:'+pack['revision'];page.locator('#regionOpenAll').click();page.locator('#regionMapView').wait_for();assert 'Destination: selected' in page.locator('#regionRouteEndpoints').inner_text();assert page.locator('#regionRouteCalculate').is_disabled()
    assert page.locator('#regionGPS').inner_text()=='Show GPS';assert not external,external;assert not errors,errors
    saved=page.evaluate("""()=>OfflineNav.save(localStorage,{mode:'drive',from:'Synthetic start',to:'Synthetic finish',points:[[101.7,3.1],[101.701,3.101]],target:[101.701,3.101],steps:[]}).id""")
    page.goto(base+'offline-nav.html#open='+saved,wait_until='domcontentloaded')
    page.locator('#routeDetail').wait_for()
    page.evaluate("""()=>{window.nativeEvents=0;window.addEventListener('marauder-native-connectivity',()=>nativeEvents++);AndroidOfflineWorkspace.reportConnection(true)}""")
    assert page.locator('#routeConnectivity').inner_text().startswith('Online')
    page.evaluate("AndroidOfflineWorkspace.reportConnection(false)")
    assert page.locator('#routeConnectivity').inner_text().startswith('Offline')
    page.evaluate("AndroidOfflineWorkspace.reportConnection(false);AndroidOfflineWorkspace.reportConnection(true)")
    assert page.evaluate("nativeEvents") == 3
    assert page.locator('#routeConnectivity').inner_text().startswith('Online')
    assert page.locator('#routeDetail').is_visible()
    assert page.locator('#routeName').inner_text()=='Synthetic start → Synthetic finish'
    assert page.locator('#routeReturnOnline').is_disabled(), 'handoff needs a fresh stationary fix'
    assert not external,external;assert not errors,errors
    page.locator('#apkVoiceSettings summary').click()
    assert page.locator('#apkVoiceChoice option').all_text_contents()==['Automatic (on-device)','Local English MY · en-MY','Local English UK · en-GB']
    page.locator('#apkVoiceChoice').select_option('uk')
    page.locator('#apkVoiceSample').click()
    assert page.evaluate('voiceSpoken.at(-1).slice(0,3)')==['uk','en-GB',.8]
    page.locator('#routeLanguage').select_option('ms')
    assert page.locator('#apkVoiceSample').is_disabled()
    page.locator('#routeLanguage').select_option('zh')
    page.locator('#apkVoiceSample').click()
    assert page.evaluate('voiceSpoken.at(-1).slice(0,3)')==['zh','zh-CN',.8]
    page.locator('#routeLanguage').select_option('en')
    assert page.locator('#apkVoiceChoice').input_value()=='uk'
    preview=page.locator('#apkMapPreview')
    assert preview.is_visible() and preview.is_enabled()
    page.locator('#gpsStart').click()
    assert preview.is_disabled() and page.evaluate('gpsStarts')==1
    assert page.locator('#apkVoiceSample').is_disabled()
    page.evaluate("window.lateFix=gpsWatch;window.dispatchEvent(new Event('marauder-native-pause'))")
    assert preview.is_enabled() and page.evaluate('gpsStops')==1
    assert 'GPS paused' in page.locator('#gpsStatus').inner_text()
    page.evaluate("lateFix({coords:{longitude:101.7,latitude:3.1,accuracy:8,speed:3,heading:90},timestamp:Date.now()});window.dispatchEvent(new Event('marauder-native-resume'))")
    assert page.evaluate('gpsStarts')==1 and page.locator('#gpsStart').is_enabled()
    assert page.url.endswith('#open='+saved)
    preview.click()
    page.locator('#regionMapView').wait_for()
    assert page.locator('#region3D').get_attribute('aria-pressed')=='true'
    assert page.locator('#regionSavedRoute').input_value()=='current'
    assert page.locator('#regionGPS').inner_text()=='Show GPS'
    assert page.evaluate('gpsStarts')==0
    assert page.locator('#apkReturnSavedRouteInside').is_visible()
    page.locator('#regionGPS').evaluate('(btn)=>btn.click()')
    assert page.evaluate('gpsStarts')==1
    assert page.locator('#apkReturnSavedRouteInside').get_attribute('aria-disabled')=='true'
    page.locator('#apkReturnSavedRouteInside').evaluate('(link)=>link.click()')
    assert page.locator('#regionMapView').is_visible()
    assert 'Stop GPS' in page.locator('#regionGpsStatus').text_content()
    page.locator('#regionGPS').evaluate('(btn)=>btn.click()')
    assert page.evaluate('gpsStops')==1
    assert page.locator('#apkReturnSavedRouteInside').get_attribute('aria-disabled')=='false'
    page.locator('#apkReturnSavedRouteInside').click()
    page.locator('#routeDetail').wait_for()
    assert page.locator('#routeName').inner_text()=='Synthetic start → Synthetic finish'
    assert page.evaluate('gpsStarts')==0
    page.goto(base+'offline-area.html?previewRoute=missing&previewRoute='+saved,wait_until='domcontentloaded')
    page.get_by_text('Saved driving route not found.',exact=False).wait_for()
    assert not page.locator('#regionMapView').is_visible()
    assert not errors,errors
    assert not external,external
    # A synthetic bend enters the visible maneuver region only on a matched near fix.
    page.goto(base+'offline-nav.html',wait_until='domcontentloaded')
    bend=page.evaluate("""()=>{const points=[[101.700,3.1],[101.704,3.1],[101.704,3.104]];return OfflineNav.save(localStorage,{mode:'drive',from:'Bend start',to:'Bend finish',points,target:points.at(-1),steps:OfflineCues.cues({points})}).id}""")
    page.goto(base+'offline-nav.html?case=junction#open='+bend,wait_until='domcontentloaded')
    page.locator('#routeDetail').wait_for()
    page.locator('#gpsStart').click()
    page.evaluate("""()=>gpsWatch({coords:{longitude:101.701,latitude:3.1,accuracy:7,speed:11,heading:90},timestamp:Date.now()-9000})""")
    assert 'matched to saved path' in page.locator('#gpsStatus').text_content(), (page.locator('#gpsStatus').text_content(),errors)
    assert page.locator('#routeCueDiagram').is_hidden()
    page.evaluate("""()=>gpsWatch({coords:{longitude:101.70285,latitude:3.1,accuracy:7,speed:11,heading:90},timestamp:Date.now()-1000})""")
    page.locator('#routeCueDiagram').wait_for()
    assert 'Upcoming turn' in page.locator('#routeCueDiagram').inner_text()
    assert 'no verified lanes' in page.locator('#routeCueDiagram').inner_text()
    # A device clock correction must retire stale guidance without restarting GPS.
    page.evaluate('''()=>{window.adjustedClock=Date.now()-3600000;Date.now=()=>adjustedClock;
      window.freshSavedFix=()=>gpsWatch({coords:{longitude:101.70285,latitude:3.1,accuracy:7,speed:11,heading:90},timestamp:Date.now()});
      freshSavedFix();}''')
    assert page.locator('#routeCueDiagram').is_hidden(), 'pre-correction turn cue stayed visible'
    assert 'recovering' in page.locator('#gpsStatus').text_content()
    page.evaluate('adjustedClock+=1500;freshSavedFix()')
    page.locator('#routeCueDiagram').wait_for()
    assert 'matched to saved path' in page.locator('#gpsStatus').text_content()
    assert page.evaluate('gpsStarts===1&&gpsStops===0')
    page.evaluate('adjustedClock+=1000')
    page.evaluate("""()=>gpsWatch({coords:{longitude:101.70285,latitude:3.1,accuracy:90,speed:11,heading:90},timestamp:Date.now()})""")
    assert page.locator('#routeCueDiagram').is_hidden()
    page.locator('#gpsStop').click()
    assert not errors,errors
    assert not external,external
    # Install the real pinned MapLibre distribution before running for this additional check.
    if (assets/'assets/vendor/maplibre/manifest.json').is_file():
        page.goto(base+'offline-area.html?custom=1&apkDownload=1',wait_until='domcontentloaded')
        assert page.locator('#customPicker').is_hidden(), 'await the native network report; never trust the adapter alone'
        with page.expect_request('https://tiles.openfreemap.org/styles/liberty'):
            page.evaluate('AndroidOfflineWorkspace.reportConnection(true)')
        page.locator('#customPicker').wait_for()
        page.evaluate('AndroidOfflineWorkspace.reportConnection(false)')
        page.locator('#customPicker').wait_for(state='hidden')
        assert all(u=='https://tiles.openfreemap.org/styles/liberty' for u in external),external
        assert not errors,errors
    browser.close()
print('PASS: staged APK shell, real synthetic IndexedDB coverage selection, destination restoration, no GPS auto-start protected saved guidance and online picker isolation in intercepted Chromium origin.')
