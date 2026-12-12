"""Actual offline-area UI and browser storage; synthetic neighbourhoods only."""
from pathlib import Path
from urllib.parse import urlsplit
import mimetypes
from playwright.sync_api import sync_playwright
from browser_config import browser_options

root = Path(__file__).resolve().parents[1]
base = 'https://saved-map-fixture.test'
key = 'marauder-offline-area-selection.v1'
with sync_playwright() as pw:
    browser = pw.chromium.launch(**browser_options(), headless=True, args=['--no-sandbox'])
    ctx = browser.new_context(viewport={'width': 390, 'height': 844}, service_workers='block')
    page = ctx.new_page()
    page.set_default_timeout(5000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))

    def serve(route):
        url = urlsplit(route.request.url)
        if url.netloc == 'saved-map-fixture.test':
            if url.path == '/seed':
                route.fulfill(content_type='text/html', body='<html><body><script src="/assets/smart-tools.js"></script><script src="/assets/offline-area.js"></script><script src="/assets/lanes.js"></script><script src="/assets/offline-nav.js"></script></body></html>')
                return
            path = root / url.path.lstrip('/')
            if path.is_file():
                route.fulfill(body=path.read_bytes(), content_type=mimetypes.guess_type(path)[0] or 'application/octet-stream')
                return
        route.fulfill(status=404, body='')

    ctx.route('**/*', serve)
    page.goto(base + '/seed')
    seed = page.evaluate("""async () => {
      const make=(id,lon,name)=>{
        const c=[lon,3.1],d=OfflineArea.normalize({elements:[{type:'way',id:1,nodes:[1,2],tags:{highway:'residential',name},geometry:[{lon,lat:3.1},{lon:lon+.001,lat:3.1}]}]},c,2000,name);
        return {...d,id};
      };
      const first=make('first-area',101.6,'First neighbourhood'),second=make('second-area',101.7,'Second neighbourhood');
      const db=await new Promise((resolve,reject)=>{
        const r=indexedDB.open('marauder-offline-area',1);
        r.onupgradeneeded=()=>r.result.createObjectStore('maps');r.onsuccess=()=>resolve(r.result);r.onerror=reject;
      });
      await new Promise((resolve,reject)=>{
        const t=db.transaction('maps','readwrite');
        t.objectStore('maps').put([first,second],'area');t.oncomplete=resolve;t.onerror=reject;
      });
      db.close();
      const route=OfflineNav.save(localStorage,{mode:'walk',from:'Synthetic start',to:'Synthetic end',points:[[101.6,3.1],[101.601,3.1]],target:[101.601,3.1]});
      return {route:OfflineNav.read(localStorage)[0]?.id,first};
    }""")
    assert seed['route']

    def selected(expected):
        page.wait_for_function("value=>document.getElementById('areaSelect').value===value", arg=expected)

    page.goto(base + '/offline-area.html')
    selected('first-area')
    page.locator('#areaSelect').select_option('second-area')
    selected('second-area')
    assert page.locator('#areaTitle').inner_text() == 'Second neighbourhood'
    page.reload()
    page.get_by_text('Saved map loaded.',exact=True).wait_for()
    assert page.locator('#areaSelect').input_value() == 'second-area', 'refresh reset the selected saved map'
    assert page.locator('#areaTitle').inner_text() == 'Second neighbourhood'
    # A synthetic delayed GPS result must not overwrite a hand-entered offline origin.
    page.evaluate('''()=>{
      window.gpsJobs=[];
      Object.defineProperty(navigator,'geolocation',{configurable:true,value:{
        getCurrentPosition(ok,fail){gpsJobs.push({ok,fail});},clearWatch(){},
      }});
      window.fixGPS=(i,lon)=>gpsJobs[i].ok({timestamp:Date.now(),coords:{longitude:lon,latitude:3.1,accuracy:7}});
      document.getElementById('areaPlan').open=true;
    }''')
    gps=page.locator('#areaWalkGPS')
    manual=page.locator('#areaWalkFrom')
    gps.click()
    manual.fill('3.1, 101.7005')
    page.evaluate('fixGPS(0,101.7008)')
    assert manual.input_value()=='3.1, 101.7005', 'late GPS overwrote the manually entered route start'
    gps.click()
    gps.click()
    page.evaluate('gpsJobs[1].fail()')
    page.evaluate('fixGPS(2,101.7004)')
    assert manual.input_value()=='3.100000, 101.700400'
    page.evaluate('fixGPS(1,101.7007)')
    assert manual.input_value()=='3.100000, 101.700400', 'stale GPS replaced the latest request'
    gps.click()
    page.locator('#areaSelect').select_option('first-area')
    page.evaluate('fixGPS(3,101.6004)')
    assert manual.input_value()=='' and page.locator('#areaWalkStatus').inner_text()==''
    page.locator('#areaSelect').select_option('second-area')
    gps.click()
    page.locator('#areaMode').select_option('walk' if page.locator('#areaMode').input_value()!='walk' else 'wheelchair')
    page.evaluate('fixGPS(4,101.7004)')
    assert manual.input_value()=='' and 'Start set' not in page.locator('#areaWalkStatus').inner_text()
    page.evaluate("()=>{window.gpsNormal=navigator.geolocation.getCurrentPosition;navigator.geolocation.getCurrentPosition=()=>{throw Error('Synthetic denied access')};}")
    gps.click()
    assert 'Location unavailable.' in page.locator('#areaWalkStatus').inner_text()
    page.evaluate('()=>{navigator.geolocation.getCurrentPosition=gpsNormal;}')
    gps.click()
    page.evaluate('fixGPS(5,101.7004)')
    assert manual.input_value()=='3.100000, 101.700400'
    page.evaluate("(area)=>window.dispatchEvent(new CustomEvent('regional-map-open',{detail:area}))",seed['first'])
    assert page.locator('#areaTitle').inner_text() == 'First neighbourhood'
    page.evaluate("window.dispatchEvent(new Event('regional-map-closed'))")
    selected('second-area')
    page.goto(base+'/offline-area.html#replan='+seed['route'])
    page.reload()
    selected('first-area')
    page.get_by_text('Saved destination and walk profile loaded.',exact=False).wait_for()
    page.goto(base+'/offline-area.html')
    page.reload()
    selected('second-area')
    page.once('dialog',lambda d:d.accept())
    page.locator('#areaDelete').click()
    page.get_by_text('Downloaded map deleted.',exact=True).wait_for()
    selected('first-area')
    page.reload()
    selected('first-area')

    # A stale stored identifier or denied preference API cannot prevent map loading.
    page.evaluate('key=>localStorage.setItem(key,"missing-area")',key)
    page.reload()
    selected('first-area')
    page.add_init_script("""(()=>{
      const key='marauder-offline-area-selection.v1';
      for(const op of ['getItem','setItem','removeItem']){
        const call=Storage.prototype[op];
        Storage.prototype[op]=function(k,...rest){if(k===key)throw Error('Preference unavailable');return call.call(this,k,...rest);}
      }
    })()""")
    page.reload()
    selected('first-area')
    assert not errors, errors
    browser.close()
print('PASS: saved neighbourhood selection, explicit replan and offline GPS start respect current map and edits.')
