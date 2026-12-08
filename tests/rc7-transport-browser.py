"""Transport selection and dispatch in the real interface, with routing calls replaced by spies."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
source=(root/'tests/rc5-settings-browser.py').read_text(); ns={'__file__':str(root/'tests/rc5-settings-browser.py'),'__name__':'fixture'};exec(source.split('with sync_playwright() as pw:')[0],ns)
html,pre,mock=ns['html'],ns['pre'],ns['mock']
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for w,h in [(360,640),(390,844),(1440,900)]:
  page=b.new_page(viewport={'width':w,'height':h},is_mobile=w<500,has_touch=w<500); errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());page.set_content(html.replace('<head>','<head>'+pre+mock),wait_until='domcontentloaded');page.locator('#introSkip').click();page.wait_for_function("!document.querySelector('.app').classList.contains('map-blocked')")
  page.evaluate("window.modeCalls=[];calculateDrivingRoute=()=>modeCalls.push(activeMode==='rail'?'rail':'drive');standaloneWalk=(a,b,p)=>modeCalls.push(p);mobilityRoute=p=>modeCalls.push(p);void 0")
  assert page.locator('#driveModeBtn').get_attribute('aria-pressed')=='true';assert page.locator('#routeBtn').inner_text()=='Find driving route';page.locator('#routeBtn').click()
  for id,label,profile in [('cycleRouteBtn','Find cycling route','cycle'),('motorcycleRouteBtn','Find motorcycle route','motorcycle')]:
   page.locator('#'+id).click();assert page.locator('#'+id).get_attribute('aria-pressed')=='true';assert page.locator('#routeBtn').inner_text()==label;page.locator('#routeBtn').click()
  for id,label in [('walkRouteBtn','Find walking route'),('wheelRouteBtn','Find wheelchair route')]:
   page.locator('#walkModeSummary').click();page.locator('#'+id).click();assert page.locator('#walkMenu').get_attribute('data-selected')=='true';assert page.locator('#routeBtn').inner_text()==label;page.locator('#routeBtn').click()
  page.locator('[data-tab=rail]').click();assert page.locator('#roadModeOptions').is_hidden();assert page.locator('#routeBtn').inner_text()=='Find public transport';page.locator('#routeBtn').click()
  page.locator('[data-tab=drive]').click();assert page.locator('#roadModeOptions').is_visible();assert page.locator('#driveModeBtn').get_attribute('aria-pressed')=='true';page.locator('#routeBtn').click();assert page.evaluate('modeCalls')==['drive','cycle','motorcycle','normal','wheelchair','rail','drive'],page.evaluate('modeCalls')
  # no horizontal overflow for all four mode controls
  area=page.locator('#roadModeOptions').bounding_box()
  for id in ['driveModeBtn','walkMenu','cycleRouteBtn','motorcycleRouteBtn']:
   bb=page.locator('#'+id).bounding_box();assert bb['x']>=area['x']-1 and bb['x']+bb['width']<=area['x']+area['width']+1,(w,id,bb,area)
  assert not errors,errors;page.close()
 b.close()
print('PASS: 3 viewport transport tests; driving default, route dispatch for 5 road profiles and transit, mode reset, layout bounds')
