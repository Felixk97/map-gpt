"""Actual HTML/CSS and scripts, injected local assets, simulated map readiness; no live map claims."""
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from pathlib import Path
import re,json,sys
root=Path(__file__).resolve().parents[1]; out=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'visual';out.mkdir(parents=True,exist_ok=True)
html=(root/'index.html').read_text()
html=re.sub(r'<link\b[^>]*href="(\./assets/[^" ?]+\.css)(?:\?[^" ]*)?"[^>]*>',lambda m:'<style>'+ (root/m[1]).read_text()+'</style>',html)
html=re.sub(r'<script\s+src="(\./assets/[^"?]+\.js)(?:\?[^" ]*)?"[^>]*></script>',lambda m:'<script>'+ (root/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
html=re.sub(r'<script\s+src="https?://[^\"]+"[^>]*></script>','',html)
html=re.sub(r'<link\b[^>]*href="https?://[^\"]+"[^>]*>','',html)
pre='''<script>const mkStore=()=>{let data={};return {getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=String(v),removeItem:k=>delete data[k]}};Object.defineProperty(window,'localStorage',{value:mkStore()});Object.defineProperty(window,'sessionStorage',{value:mkStore()});</script>'''
mock='''<script>class MockMap{constructor(){this.handlers={};this.layers=new Map();this.sources=new Map();document.getElementById('map').style.background='#e4e9ed';setTimeout(()=>this.handlers.load?.forEach(fn=>fn()),50)} on(e,fn){(this.handlers[e]??=[]).push(fn);return this} once(e,fn){return this.on(e,fn)} addControl(){} getStyle(){return {layers:[]}} getLayer(id){return this.layers.get(id)} addLayer(l){this.layers.set(l.id,l)} setLayoutProperty(){} setPaintProperty(){} getSource(id){return this.sources.get(id)} addSource(id){this.sources.set(id,{setData(){}})} isStyleLoaded(){return true} getCenter(){return {lng:101.6869,lat:3.139}} getZoom(){return 12} resize(){} getPitch(){return 0} easeTo(){} getBearing(){return 0} getContainer(){return document.getElementById('map')} } window.maplibregl={Map:MockMap,NavigationControl:class{}};</script>'''
results=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for name,w,h in [('small',360,640),('mobile',390,844),('desktop',1440,900)]:
  for ready in [False,True]:
   page=b.new_page(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',device_scale_factor=1)
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('**/*',lambda r:r.abort())
   page.set_content(html.replace('<head>','<head>'+pre+(mock if ready else '')),wait_until='domcontentloaded',timeout=15000)
   page.wait_for_timeout(300);page.locator('#introSkip').click();page.wait_for_timeout(150)
   if ready:
    assert page.locator('#mapAvailability').is_hidden(),name
    # Map is a mock, and no road or current location is fabricated.
    box=page.locator('.sidebar').bounding_box();items={}
    for id in ['routeBtn','walkMenu','cycleRouteBtn','motorcycleRouteBtn','swap','clear','clearFrom','clearTo']:
     r=page.locator('#'+id).bounding_box();assert r['x']>=box['x']-1 and r['x']+r['width']<=box['x']+box['width']+1,(name,id,r,box);assert r['y']+r['height']<=box['y']+box['height']+1,(name,id,r,box);items[id]=r
    assert page.locator('#wheelRouteBtn').is_hidden();page.screenshot(path=str(out/f'{name}-home-simulated.png'))
    page.locator('[data-tab="rail"]').click();assert page.locator('#rail').is_visible();assert page.locator('#routeBtn').inner_text()=='Find public transport';page.screenshot(path=str(out/f'{name}-transit-simulated.png'))
   else:
    assert page.locator('#mapAvailability').is_visible();assert page.locator('#mapAvailabilityTitle').inner_text()=='Online map unavailable';assert page.locator('#mapRetry').is_visible();assert page.locator('.map-controls').is_hidden();assert page.locator('.sidebar').is_hidden();assert page.locator('.availability-actions a').count()==6
    for a in page.locator('.availability-actions a').all():assert (root/a.get_attribute('href')).exists()
    page.evaluate("window.dispatchEvent(new Event('offline'));window.dispatchEvent(new Event('online'))")
    page.screenshot(path=str(out/f'{name}-map-unavailable.png'));items={}
   assert not errors,(name,ready,errors)
   results.append({'viewport':name,'simulatedMapReady':ready,'actionBounds':items,'errors':errors});page.close()
 b.close()
(out/'interface-results.json').write_text(json.dumps(results,indent=2));print('6 V86 full-page viewport checks passed (3 missing-map, 3 simulated map-ready)')
