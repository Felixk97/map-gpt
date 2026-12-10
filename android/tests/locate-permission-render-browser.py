"""Staged Android map-first home with real Chromium/MapLibre and synthetic cached responses."""
from pathlib import Path
from urllib.parse import urlsplit
import json,mimetypes,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
home=root/'android/app/build/generated/offlineAssets/workspace/home'
base='https://jalantuju.netlify.app/'
features=[]
for i in range(28):
 angle=3.07+i*.005
 features.append(dict(type='Feature',properties={'color':f'#{(7+i*7)%255:02x}{(13+i*11)%255:02x}{(63+i*17)%255:02x}'},geometry=dict(type='LineString',coordinates=[[101.61,angle],[101.77,angle+.004]])))
style={'version':8,'sources':{'cached-fixture':{'type':'geojson','data':{'type':'FeatureCollection','features':features}}},'layers':[{'id':'background','type':'background','paint':{'background-color':'#d4e4f6'}},{'id':'fixture','type':'line','source':'cached-fixture','paint':{'line-color':['get','color'],'line-width':6}}]}
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 def setup(cold=False,cached=True,reconnect_fixture=False,dpr=1,battery=False,defer_style=False,native=False):
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=dpr,service_workers='block',**({'user_agent':'Android MaraudersMapAndroid/178'} if native else {}));page=ctx.new_page();page.set_default_timeout(11000);errors=[];mainnav=[];route_calls=[];style_requests=0
    page.style_attempts=[]
    page.rescue_attempts=[]
    page.pending_style=[]
    page.permission_requests=[]
    def classify(request):
       url=urlsplit(request.url)
       if url.hostname=='tiles.openfreemap.org' and url.path=='/styles/liberty':page.style_attempts.append(request.url)
       if url.hostname=='tile.openstreetmap.org' and url.path.endswith('.png'):page.rescue_attempts.append(request.url)
    page.on('request',classify)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('framenavigated',lambda frame:mainnav.append(frame.url) if frame==page.main_frame else None)
    def serve(r):
       nonlocal style_requests
       u=urlsplit(r.request.url)
       if u.hostname=='jalantuju.netlify.app':
          if native and u.path=='/__android_location_permission':
             from urllib.parse import parse_qs
             page.permission_requests.append(int(parse_qs(u.query)['request'][0]))
             r.fulfill(status=204,body='');return
          if u.path in ('/.netlify/functions/route','/.netlify/functions/routing','/.netlify/functions/rail'):route_calls.append(u.path)
          local=home/(u.path.lstrip('/') or 'index.html')
          if local.is_file():
             mime='application/javascript' if local.suffix in ('.mjs','.js') else mimetypes.guess_type(local.name)[0] or 'application/octet-stream'
             r.fulfill(status=200,content_type=mime,body=local.read_bytes());return
       if u.hostname=='tiles.openfreemap.org' and u.path=='/styles/liberty':
          style_requests+=1
          if defer_style:page.pending_style.append(r);return
          if cached or (reconnect_fixture and style_requests>1):
             r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(style));return
       r.fulfill(status=404,body='')
    ctx.route('**/*',serve)
    page.add_init_script(f"""Object.defineProperty(navigator,'onLine',{{configurable:true,value:{'false' if cold else 'true'}}});window.gpsWatch=[];window.gpsStopped=[];window.gpsOneShots=[];Object.defineProperty(navigator,'geolocation',{{value:{{getCurrentPosition(ok,err){{gpsOneShots.push([ok,err]);}},watchPosition(ok,err){{gpsWatch.push([ok,err]);return gpsWatch.length}},clearWatch(id){{gpsStopped.push(id)}}}}}});window.giveFix=(index,lon,accuracy=7)=>gpsWatch[index][0]({{timestamp:Date.now(),coords:{{longitude:lon,latitude:3.1,accuracy,speed:0,heading:0}}}});""")
    if battery:page.add_init_script("if(location.origin==='https://jalantuju.netlify.app')localStorage.setItem('marauder.preferences.v40', JSON.stringify({battery:true}))")
    page.goto(base,wait_until='domcontentloaded');page.wait_for_function('!!window.AndroidMapHome')
    page.evaluate('AndroidMapHome.connection('+('false' if cold else 'true')+')')
    return ctx,page,errors,mainnav,route_calls

 from time import monotonic
 import os
 baseline=os.getenv('MAP_PERMISSION_RENDER_BASELINE')=='1'
 for case in ('resume','edited','disconnected','backgrounded'):
    if baseline and case!='resume':continue
    ctx,page,errors,nav,calls=setup(native=True)
    page.wait_for_function('mapReady===true')
    page.locator('#locate').click()
    deadline=monotonic()+8
    while not page.permission_requests and monotonic()<deadline:page.wait_for_timeout(50)
    assert len(page.permission_requests)==1
    token=page.permission_requests[0]
    page.evaluate("""()=>{const driver=map.getCanvas().getContext('webgl2');window.loseGL=driver.getExtension('WEBGL_lose_context');window.glLost=0;window.glRestored=0;map.on('webglcontextlost',()=>glLost++);map.on('webglcontextrestored',()=>glRestored++);loseGL.loseContext();}""")
    page.wait_for_function('glLost===1&&!mapReady')
    page.evaluate(f'AndroidMapHome.locationPermissionResult({token},true)')
    assert page.locator('#locate').is_enabled() and page.evaluate('gpsOneShots.length===0')
    # While renderer is unavailable the input is hidden; simulate a newer state update.
    if case=='edited':page.evaluate("$('from').value='Fictional new origin';locationEpoch++;")
    if case=='disconnected':page.evaluate('AndroidMapHome.connection(false);AndroidMapHome.connection(true)')
    if case=='backgrounded':page.evaluate('AndroidMapHome.pause();AndroidMapHome.resume()')
    page.evaluate('loseGL.restoreContext()')
    page.wait_for_function('glRestored===1&&mapReady',timeout=9000)
    if baseline:
       assert page.evaluate("gpsOneShots.length===0&&$('from').value!=='My location'")
       print('REPRODUCED visible Locate grant before actual WebGL restore never starts one-shot location')
    elif case=='resume':
       page.wait_for_function('gpsOneShots.length===1')
       page.evaluate("window.dispatchEvent(new Event('marauder-map-ready'));AndroidMapHome.resume()")
       assert page.evaluate('gpsOneShots.length===1')
       page.evaluate("gpsOneShots[0][0]({timestamp:Date.now(),coords:{longitude:101.71,latitude:3.1,accuracy:8}})")
       page.wait_for_function("$('from').value==='My location'")
    else:
       page.wait_for_timeout(100)
       assert page.evaluate("gpsOneShots.length===0&&$('from').value!=='My location'"),case
    assert len(nav)==1 and not errors,errors
    ctx.close()
 b.close()
 if not baseline:print('PASS actual Android staged Locate resumes once after WebGL restoration; edited, disconnected, paused retries suppressed')
