"""Simulate staged UI with mock origin/storage. Does not exercise Android WebView or persistent IndexedDB."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import hashlib,json,sys,re
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
assets=root/'android/app/build/generated/offlineAssets/workspace'
raw=json.dumps({'mapDetailVersion':2,'elements':[{'type':'way','id':123,'nodes':[1,2],'tags':{'highway':'primary','name':'Synthetic road'},'geometry':[{'lon':101.7,'lat':3.1},{'lon':101.701,'lat':3.101}]}]},separators=(',',':')).encode()
c={'id':'s1','name':'Synthetic section','center':[101.7,3.1],'size':4000,'detail':'detail','mapDetailVersion':2,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}
pack={'id':'sample','name':'Synthetic fixture','sourceDate':'2026-12-01','revision':'a'*64,'bytes':len(raw),'chunks':[c]}
with sync_playwright() as pw:
    b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(8000)
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(assets/'offline-area.html').read_text(),flags=re.S))
    p.evaluate('''({pack,raw,hash})=>{const data=new Map();window.testStore=data;data.set('pack:'+pack.id+':'+pack.revision,pack);data.set('chunk:'+pack.id+':'+pack.revision+':s1',new TextEncoder().encode(raw));Object.defineProperty(window,'indexedDB',{configurable:true,value:{open(){let r={};queueMicrotask(()=>{r.result={close(){},transaction(){const t={objectStore(){const done=v=>{let q={result:v};queueMicrotask(()=>t.oncomplete?.());return q;};return {get:k=>done(data.get(k)),getKey:k=>done(data.has(k)?k:undefined),getAllKeys:()=>done([...data.keys()]),put:(v,k)=>{data.set(k,v);return done(k)},delete:k=>{data.delete(k);return done(undefined)}}}};return t}};r.onsuccess?.()});return r}}});const ls={};Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>ls[k]||null,setItem:(k,v)=>ls[k]=v,removeItem:k=>delete ls[k]}});Object.defineProperty(window,'crypto',{configurable:true,value:{subtle:{digest:async()=>Uint8Array.from(hash.match(/../g).map(x=>parseInt(x,16))).buffer}}});window.testOnline=false;Object.defineProperty(navigator,'onLine',{get:()=>window.testOnline});window.fetch=async u=>{throw Error('Network disabled in simulation')};}''',{'pack':pack,'raw':raw.decode(),'hash':c['sha256']})
    for f in ['smart-tools.js','lanes.js','offline-cues.js','offline-nav.js','offline-area.js','area-gestures.js','offline-area-ui.js','region-pack.js','regional-route.js','regional-progress.js','android-offline-workspace.js','native-graph-adapter.js','native-route-comparison.js']:
        p.add_script_tag(path=str(assets/'assets'/f))
    view=(assets/'assets/regional-view.js').read_text().replace("location.href='./offline-nav.html#open='+encodeURIComponent(saved.id);","window.testOpened='./offline-nav.html#open='+encodeURIComponent(saved.id);")
    view=view.replace("location.href=url;}","window.testOnlineReview=url;}")
    p.add_script_tag(content=view)
    # about:blank cannot expose the app's actual origin/search here. Inject only those values into test copies.
    s=(assets/'assets/region-pack-ui.js').read_text().replace('window.AndroidOfflineWorkspace.target(location.search)',"window.AndroidOfflineWorkspace.target('?select=1&lat=3.1&lon=101.7')")
    s=s.replace("new URLSearchParams(location.search).get('apkDownload')==='1'","true").replace("location.href='./amap-download.html'","window.testAmapNext='./amap-download.html'")
    p.add_script_tag(content=s)
    p.get_by_text('Saved road section verified near destination.',exact=False).wait_for();assert p.locator('#regionSelect').input_value()=='sample:'+pack['revision']
    p.locator('#regionAmapNext').wait_for();assert p.locator('#regionAmapNext').is_disabled()
    p.evaluate("testOnline=true;window.dispatchEvent(new Event('online'))");assert p.locator('#regionAmapNext').is_disabled()
    p.evaluate("AndroidOfflineWorkspace.reportConnection(true)");p.wait_for_function("!document.getElementById('regionAmapNext').disabled");p.evaluate("window.dispatchEvent(new Event('marauder-native-pause'))");assert p.locator('#regionAmapNext').is_disabled();p.evaluate("window.dispatchEvent(new Event('marauder-native-resume'))");p.locator('#regionAmapNext').click();p.wait_for_function("window.testAmapNext === './amap-download.html'")
    # A delayed successful storage check may not open another activity after a pause/resume.
    p.evaluate("()=>{window.testAmapNext=null;window.originalVerify=AndroidOfflineWorkspace.verifyDownload;AndroidOfflineWorkspace.verifyDownload=()=>new Promise(r=>window.finishDownloadReview=r);}")
    p.locator('#regionAmapNext').click();p.wait_for_function("typeof finishDownloadReview==='function'");p.evaluate("window.dispatchEvent(new Event('marauder-native-pause'));window.dispatchEvent(new Event('marauder-native-resume'));finishDownloadReview('ready')")
    p.wait_for_function("!document.getElementById('regionAmapNext').disabled");assert p.evaluate('testAmapNext') is None
    p.evaluate('()=>{AndroidOfflineWorkspace.verifyDownload=originalVerify;}')
    # Remove metadata after the UI's completion check; no optional handoff should start.
    p.evaluate("window.testAmapNext=null;window.savedMetaKey=[...testStore.keys()].find(k=>k.startsWith('pack:'));window.savedMeta=testStore.get(savedMetaKey);testStore.delete(savedMetaKey)")
    p.locator('#regionAmapNext').click();p.get_by_text('Saved package changed.',exact=False).wait_for();assert p.evaluate('testAmapNext') is None;assert p.locator('#regionAmapNext').is_hidden()
    p.evaluate("testStore.set(savedMetaKey,savedMeta)");p.locator('#regionRefresh').click();p.locator('#regionAmapNext').wait_for()
    p.evaluate("testOnline=false;AndroidOfflineWorkspace.reportConnection(false);window.dispatchEvent(new Event('offline'))");assert p.locator('#regionAmapNext').is_disabled()
    p.locator('#regionOpenAll').click();p.locator('#regionMapView').wait_for();assert 'Destination: selected' in p.locator('#regionRouteEndpoints').text_content();assert p.locator('#regionRouteCalculate').is_disabled();assert p.locator('#regionGPS').text_content()=='Show GPS';assert not errors,errors
    p.evaluate("""()=>{window.confirm=()=>true;window.pendingFixes=[];Object.defineProperty(navigator,'geolocation',{configurable:true,value:{getCurrentPosition(ok,err){pendingFixes.push({ok,err})}}});window.finishFix=(index,speed=0)=>pendingFixes[index].ok({coords:{longitude:101.701,latitude:3.101,accuracy:8,speed},timestamp:Date.now()});window.Worker=class{postMessage(d){queueMicrotask(()=>{try{const route=RegionalRoute.plan(d.areas,d.from,d.to,d.options);this.onmessage({data:{ok:true,route,nativeComparison:d.compareNative?NativeGraphAdapter.comparison(d.areas,d.from,d.to,d.options,route):null}})}catch(e){this.onmessage({data:{ok:false,error:e.message}})}})}terminate(){}};}""")
    p.locator('#regionUseGPSStart').click();assert p.locator('#regionUseGPSStart').is_disabled();p.locator('#regionRouteClear').click();p.evaluate('finishFix(0)');assert 'Start: not set' in p.locator('#regionRouteEndpoints').text_content();assert p.locator('#regionUseGPSStart').is_enabled()
    p.locator('#regionRouteEnd').click();p.locator('#regionUseGPSStart').click();p.evaluate('finishFix(1,3)');assert 'Fresh stationary GPS' in p.locator('#regionRouteStatus').text_content();assert p.locator('#regionRouteCalculate').is_disabled()
    p.locator('#regionUseGPSStart').click();p.evaluate('finishFix(2)');assert 'Start: GPS start' in p.locator('#regionRouteEndpoints').text_content();assert p.locator('#regionRouteCalculate').is_enabled();assert p.locator('#regionGPS').text_content()=='Show GPS'
    # Test the shared map voice toggle, including a cloud-only voice that must not be selected.
    p.evaluate("""()=>{window.testVoices=[{name:'Cloud',lang:'en-MY',localService:false}];Object.defineProperty(window,'speechSynthesis',{configurable:true,value:{getVoices:()=>testVoices,cancel(){},speak(){throw Error('No speech without a matched GPS cue')}}});document.getElementById('apkMapVoice').click();}""")
    assert p.locator('#apkMapVoice').get_attribute('aria-pressed')=='false'
    p.evaluate("testVoices=[{name:'Installed',lang:'en-MY',localService:true}];document.getElementById('apkMapVoice').click()")
    assert p.locator('#apkMapVoice').get_attribute('aria-pressed')=='true'
    p.evaluate("document.getElementById('apkMapVoice').click()")
    assert p.locator('#apkMapVoice').get_attribute('aria-pressed')=='false'
    # Fake only the Android port; exercise the actual staged comparison adapter and message UI.
    p.evaluate('''()=>{const port={close(){},start(){},postMessage(s){if(s.startsWith('cancel\\n'))return;window.nativeRequest=s;const i=s.indexOf('\\n'),id=s.slice(0,i),lines=s.slice(i+1).trim().split('\\n'),h=lines[0].split(' ').map(Number),edge=lines.slice(1,1+h[1]).map(l=>l.split(' ').map(Number)).find(e=>e[1]===h[3]&&e[2]===h[4]);queueMicrotask(()=>port.onmessage({data:id+'\\n'+(edge?'found '+edge[3]+' '+h[3]+' '+h[4]:'no-path')}));}};NativeRouteComparison.connect(port);}''')
    assert p.locator('#apkNativeCompare').is_hidden();p.locator('.apk-route-diagnostics summary').click();p.locator('#apkNativeCompare').check();p.locator('#regionRouteCalculate').click();p.get_by_text('Same mapped path and distance · comparison only',exact=True).wait_for();assert p.evaluate('typeof nativeRequest')=='string';p.locator('#regionSaveDrive').wait_for();p.locator('#regionSaveDrive').click();assert p.evaluate('OfflineNav.read(localStorage).length')==1;assert p.evaluate('OfflineNav.read(localStorage)[0].drivingOptions.allowToll') is False;assert p.evaluate('OfflineNav.read(localStorage)[0].steps.length')>=1;assert p.evaluate('testOpened.startsWith("./offline-nav.html#open=")');assert not errors,errors
    # Simulate a suspended WebView clock: timers do not execute while the page is paused.
    p.evaluate("""()=>{Object.defineProperty(navigator,'geolocation',{configurable:true,value:{watchPosition(ok){window.liveFix=ok;return 1},clearWatch(){}}});window.realNow=Date.now;window.clockShift=0;Date.now=()=>realNow()+clockShift;}""")
    p.evaluate("document.getElementById('regionGPS').click();liveFix({coords:{longitude:101.701,latitude:3.101,accuracy:8,speed:4,heading:45},timestamp:Date.now()})")
    p.evaluate("window.dispatchEvent(new Event('marauder-native-resume'))")
    assert 'Waiting for fresh GPS' not in p.locator('#regionGpsStatus').text_content()
    p.evaluate("clockShift=11000;window.dispatchEvent(new Event('marauder-native-resume'))")
    assert 'Waiting for fresh GPS' in p.locator('#regionGpsStatus').text_content();assert p.locator('#apkMapGuidance').is_hidden()
    p.evaluate("Date.now=realNow;document.getElementById('regionGPS').click()")
    assert p.locator('#regionGPS').text_content()=='Show GPS';assert not errors,errors
    # Native pause stops the watch and invalidates late GPS callbacks; resuming never restarts it.
    p.evaluate("document.getElementById('regionGPS').click();window.staleFix=liveFix;window.dispatchEvent(new Event('marauder-native-pause'))")
    assert p.locator('#regionGPS').text_content()=='Show GPS';assert 'GPS paused' in p.locator('#regionGpsStatus').text_content()
    p.evaluate("staleFix({coords:{longitude:101.701,latitude:3.101,accuracy:8,speed:4,heading:45},timestamp:Date.now()});window.dispatchEvent(new Event('marauder-native-resume'))")
    assert p.locator('#regionGPS').text_content()=='Show GPS';assert p.locator('#apkMapGuidance').is_hidden();assert not errors,errors
    # Re-read the saved-route list, then select the exact saved route.
    p.evaluate("document.dispatchEvent(new Event('map-route-library-changed'))")
    p.evaluate("const s=document.getElementById('regionSavedRoute');s.value='0';s.onchange();");p.locator('#apkOnlineReview').wait_for(state='attached');assert p.locator('#apkOnlineReview').is_disabled()
    p.evaluate('AndroidOfflineWorkspace.reportConnection(true)');p.wait_for_function("!document.getElementById('apkOnlineReview').disabled")
    p.evaluate("document.getElementById('regionGPS').click()");p.wait_for_function("document.getElementById('apkOnlineReview').hidden")
    p.evaluate("window.dispatchEvent(new Event('marauder-native-pause'))");assert p.locator('#apkOnlineReview').is_disabled()
    p.evaluate("window.dispatchEvent(new Event('marauder-native-resume'))");p.wait_for_function("!document.getElementById('apkOnlineReview').disabled")
    p.evaluate("document.getElementById('apkOnlineReview').click()");assert p.evaluate('testOnlineReview.startsWith("./online-handoff.html?lat=")')
    p.evaluate("window.testOnlineReview=null;OfflineNav.remove(localStorage,OfflineNav.read(localStorage)[0].id);document.getElementById('apkOnlineReview').click()")
    assert p.evaluate('testOnlineReview===null');assert p.locator('#apkOnlineReview').is_hidden();assert not errors,errors;b.close()
print('PASS: saved section and destination, cancelled GPS fix, moving fix rejection, stationary GPS start, real route logic in mock worker, save/open driving reference, optional Amap download availability and native comparison message (mock storage/origin/navigation/Android port).')
