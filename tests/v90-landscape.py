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
 for name,w,h in [('landscape',844,390),('short-landscape',640,360)]:
  page=b.new_page(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort())
  page.set_content(html.replace('<head>','<head>'+pre+mock),wait_until='domcontentloaded',timeout=15000)
  page.wait_for_timeout(350);page.locator('#introSkip').click();page.wait_for_timeout(150)
  page.evaluate("""()=>{let out=document.createElement('div');out.id='testTransitResult';document.body.append(out);TransitGuide.attach({legs:[{kind:'rail',route:'LRT Sri Petaling Line',from:'Putra Heights',to:'Hang Tuah',direction:'Sentul Timur',stops:['Putra Heights','PUCHONG PRIMA','Hang Tuah']},{kind:'transfer',from:'Hang Tuah',to:'Hang Tuah',minutes:4,distance:.2},{kind:'rail',route:'KL Monorail',from:'Hang Tuah',to:'Imbi',direction:'Titiwangsa'}]},out,()=>{},()=>{}).click();}""")
  panel=page.locator('#transitGuide');button=page.locator('#tgNext');box=panel.bounding_box();btn=button.bounding_box();assert box['x']>=0 and box['x']+box['width']<=w+1 and box['y']>=0 and box['y']+box['height']<=h+1,(name,box)
  assert btn['y']+btn['height']<=h+1 and btn['height']>=44,(name,btn)
  styles=panel.evaluate("e=>({font:getComputedStyle(e).fontFamily,bg:getComputedStyle(e).backgroundColor,scroll: e.querySelector('.tg-body').scrollHeight>e.querySelector('.tg-body').clientHeight})")
  assert 'system-ui' in styles['font'] and styles['bg']=='rgb(255, 255, 255)',styles
  assert '1B' in page.locator('#tgPlatformValue').inner_text() and button.is_enabled()
  assert page.locator('#tgBoardingLine').is_visible() and 'Sri Petaling' in page.locator('#tgBoardingLine').inner_text()
  assert page.locator('#tgBoardingDirection').is_visible() and 'Sentul Timur' in page.locator('#tgBoardingDirection').inner_text()
  assert not page.locator('#tgStationDetails').evaluate('e=>e.open')
  page.locator('#tgMinimize').click();assert not button.is_visible();page.locator('#tgMinimize').click();assert button.is_visible()
  body=page.locator('#tgBody').bounding_box(); platform=page.locator('#tgPlatformValue').bounding_box(); direction=page.locator('#tgBoardingDirection').bounding_box(); assert platform['y']+platform['height']<=body['y']+body['height']+1,(name,platform,body);assert direction['y']+direction['height']<=body['y']+body['height']+1,(name,direction,body)
  page.screenshot(path=str(out/f'{name}-boarding.png'))
  assert page.locator('#tgObservedPlatform, #tgDirectionConfirmed, #tgPlatformOverride').count()==0;assert button.inner_text()=='Next'
  button.click();assert 'Get off at Hang Tuah' in page.locator('#tgTitle').inner_text();assert page.locator('#tgBoardConfirm').count()==0;assert page.locator('.tg-rail-timeline li').count()==3;assert page.locator('.tg-rail-timeline [data-state=observed]').count()==0;assert page.locator('#tgBody').evaluate('e=>e.scrollTop')==0
  if name=='mobile':page.screenshot(path=str(out/'mobile-alighting.png'))
  # ensure ride step retains footer, transfer and end action, and high contrast settings
  button.click();assert 'Transfer' in page.locator('#tgTitle').inner_text();page.locator('#tgAccessibility summary').click();page.locator('#tgContrast').check();assert panel.evaluate("e=>getComputedStyle(e).backgroundColor")=='rgb(0, 0, 0)';page.locator('#tgLargeText').check();assert panel.evaluate("e=>getComputedStyle(e).fontSize")=='18px'
  button.click();assert 'Board at Hang Tuah' in page.locator('#tgTitle').inner_text();assert button.is_enabled() and button.inner_text()=='Next';button.click();assert 'Get off at Imbi' in page.locator('#tgTitle').inner_text();page.locator('#tgStop').click();assert panel.is_hidden();assert not errors,(name,errors)
  results.append({'viewport':name,'bounds':box,'primaryButton':btn,'computedStyles':styles,'errors':errors});page.close()
 b.close()
(out/'transit-results.json').write_text(json.dumps(results,indent=2));print('V90 landscape: two viewports, visible platform, Next without form, ride and transfer, contrast and large text passed')
