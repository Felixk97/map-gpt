"""Actual HTML/CSS and scripts, injected local assets, simulated map readiness; no live map claims."""
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from pathlib import Path
import re,json,sys
root=Path(__file__).resolve().parents[1]; out=Path(sys.argv[1]) if len(sys.argv)>1 else root.parent/'settings-visual';out.mkdir(parents=True,exist_ok=True)
html=(root/'index.html').read_text()
html=re.sub(r'<link\b[^>]*href="(\./assets/[^" ?]+\.css)(?:\?[^" ]*)?"[^>]*>',lambda m:'<style>'+ (root/m[1]).read_text()+'</style>',html)
html=re.sub(r'<script\s+src="(\./assets/[^"?]+\.js)(?:\?[^" ]*)?"[^>]*></script>',lambda m:'<script>'+ (root/m[1]).read_text().replace('</script','<\\/script')+'</script>',html)
html=re.sub(r'<script\s+src="https?://[^\"]+"[^>]*></script>','',html)
html=re.sub(r'<link\b[^>]*href="https?://[^\"]+"[^>]*>','',html)
pre='''<script>const mkStore=()=>{let data={};return {getItem:k=>data[k]??null,setItem:(k,v)=>data[k]=String(v),removeItem:k=>delete data[k]}};Object.defineProperty(window,'localStorage',{value:mkStore()});Object.defineProperty(window,'sessionStorage',{value:mkStore()});</script>'''
mock='''<script>class MockMap{constructor(){this.handlers={};this.layers=new Map();this.sources=new Map();document.getElementById('map').style.background='#e4e9ed';setTimeout(()=>this.handlers.load?.forEach(fn=>fn()),50)} on(e,fn){(this.handlers[e]??=[]).push(fn);return this} once(e,fn){return this.on(e,fn)} addControl(){} getStyle(){return {layers:[]}} getLayer(id){return this.layers.get(id)} addLayer(l){this.layers.set(l.id,l)} setLayoutProperty(){} setPaintProperty(){} getSource(id){return this.sources.get(id)} addSource(id){this.sources.set(id,{setData(){}})} isStyleLoaded(){return true} getCenter(){return {lng:101.6869,lat:3.139}} getZoom(){return 12} resize(){} getPitch(){return 0} easeTo(){} getBearing(){return 0} getContainer(){return document.getElementById('map')} } window.maplibregl={Map:MockMap,NavigationControl:class{}};</script>'''

with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for name,w,h in [('small',360,640),('mobile',390,844),('desktop',1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h},is_mobile=name!='desktop',has_touch=name!='desktop',device_scale_factor=1)
  errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort())
  page.set_content(html.replace('<head>','<head>'+pre+mock),wait_until='domcontentloaded',timeout=15000)
  page.wait_for_timeout(300);page.locator('#introSkip').click();page.wait_for_timeout(150)
  for id in ['smartTools','wheelPreferences','journeyTools','toggle3d','railAccessibleWalk','offlinePrepare','localTolls','busRefBtn']:
   el=page.locator('#'+id);assert el.count()==1 and el.is_hidden(),(name,id)
  assert page.locator('#settingsOpen').is_visible() and page.locator('#routeBtn').is_visible()
  page.locator('#settingsOpen').click();assert page.locator('#settingsDialog').is_visible();assert page.locator('#settingsOpen').get_attribute('aria-expanded')=='true';assert page.evaluate('document.activeElement.id')=='settingsClose'
  page.screenshot(path=str(out/f'{name}-settings.png'))
  page.locator('#wheelPreferences > summary').click();page.locator('#wheelRestrictionsPanel > summary').click();page.locator('#wheelIncline').select_option('6');page.locator('#accessDisplayLanguage').select_option('ms');assert page.locator('#wheelPreferences > summary').inner_text()=='Keutamaan laluan mesra OKU';assert page.locator('#wheelRouteBtn').text_content()=='Kerusi roda', page.locator('#wheelRouteBtn').text_content();assert page.locator('#wheelIncline').input_value()=='6'
  page.locator('#accessDisplayLanguage').select_option('zh');assert page.locator('#wheelPreferences > summary').inner_text()=='无障碍路线偏好';page.locator('#accessDisplayLanguage').select_option('en')
  page.screenshot(path=str(out/f'{name}-accessibility.png'))
  page.locator('#settingsDone').click();assert page.locator('#settingsDialog').is_hidden();assert page.evaluate('document.activeElement.id')=='settingsOpen'
  page.locator('[data-tab="rail"]').click();assert page.locator('#rail').is_visible() and page.locator('#railAccessibleWalk').is_hidden()
  page.locator('#settingsOpen').click();page.keyboard.press('Escape');assert page.locator('#settingsDialog').is_hidden();assert page.locator('#settingsOpen').get_attribute('aria-expanded')=='false'
  page.locator('[data-tab="drive"]').click();page.locator('#settingsOpen').click();page.locator('#journeyTools summary').click();assert page.locator('#jtBattery').is_visible();page.locator('#jtBattery').check();page.locator('#settingsClose').click();page.locator('#settingsOpen').click();assert page.locator('#jtBattery').is_checked();page.locator('#settingsClose').click()
  assert not errors,(name,errors);page.close()
 b.close()
print('PASS: 3 viewport settings integration checks; hidden main controls, focus, Escape, language and preferences retained')
