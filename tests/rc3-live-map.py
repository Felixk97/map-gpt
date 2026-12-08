"""Internet-connected live MapLibre smoke test; no paid routing requests. Run from project root."""
import os
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
try:
    with sync_playwright() as pw:
        engine=os.getenv('TEST_BROWSER','chromium'); opts={'headless':True}
        if os.getenv('TEST_BROWSER_PATH'):opts['executable_path']=os.environ['TEST_BROWSER_PATH']
        browser=getattr(pw,engine).launch(**opts)
        context=browser.new_context(viewport={'width':390,'height':844}); page=context.new_page()
        errors=[]; page.on('pageerror',lambda error:errors.append(str(error)))
        # Deny local API calls, not external map style/tiles.
        page.route('**/.netlify/functions/**',lambda route:route.fulfill(status=503,content_type='application/json',body='{"error":"test API disabled"}'))
        page.goto(base,wait_until='domcontentloaded',timeout=45000)
        page.wait_for_function('typeof mapReady!=="undefined" && mapReady && map.loaded()',timeout=45000)
        assert page.locator('#map canvas').count()>0
        result=page.evaluate('''async()=>{const initial=map.getZoom();map.jumpTo({zoom:initial+1});const point=map.getCenter().toArray();const marker=new maplibregl.Marker().setLngLat(point).addTo(map);const id='rc3-smoke';map.addSource(id,{type:'geojson',data:{type:'Feature',properties:{},geometry:{type:'LineString',coordinates:[point,[point[0]+.005,point[1]+.005]]}}});map.addLayer({id,type:'line',source:id,paint:{'line-color':'#165dff','line-width':4}});const ok=!!map.getLayer(id)&&map.getZoom()>initial&&marker.getElement().isConnected;map.removeLayer(id);map.removeSource(id);marker.remove();return {ok,style:!!map.getStyle().layers.length,buildingLayer:!!map.getLayer('my-3d-buildings')};}''')
        assert result['ok'] and result['style'],result
        page.locator('#introSkip').click() if page.locator('#introSkip').is_visible() else None
        page.locator('#settingsOpen').click();page.locator('#settingsDialog summary').first.click()
        page.locator('#toggle3d').click();page.wait_for_function('map.getPitch()>20',timeout=5000)
        page.locator('#toggle3d').click();page.wait_for_function('map.getPitch()<5',timeout=5000)
        page.locator('#settingsDone').click()
        assert not errors,errors
        print(engine,'live style, canvas, zoom, marker, synthetic route layer and pitch passed',result)
        browser.close()
finally:server.shutdown();server.server_close()
