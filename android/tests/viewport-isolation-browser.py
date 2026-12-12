"""Actual staged markup/CSS and resize scheduler, with a canvas-size recorder in place of MapLibre."""
from pathlib import Path
import re,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
home=root/'android/app/build/generated/offlineAssets/workspace/home'
source=(home/'index.html').read_text()
assert 'platform-viewport.js' not in source and 'platform-viewport.css' not in source
assert 'platform-viewport.js' in (root/'index.html').read_text()
logic=source[source.index('let androidMapSize=null,'):source.index('function mapAvailability(state)')]
html=re.sub(r'<script\b[^>]*>.*?</script>','',source,flags=re.I|re.S)
def inline(m):
    href=re.search(r'href=["\']([^"\']+)',m.group())
    css=home/href.group(1).split('?')[0] if href else None
    return '<style>'+css.read_text()+'</style>' if css and css.is_file() else ''
html=re.sub(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>',inline,html,flags=re.I)
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    for ua in ['LayoutTest','Android MaraudersMapAndroid/190']:
        page=browser.new_page(viewport={'width':390,'height':844},user_agent=ua)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.route('**/*',lambda r:r.abort())
        page.set_content(html,wait_until='domcontentloaded')
        page.evaluate("document.querySelector('.app').classList.remove('map-starting');document.querySelector('.sidebar').removeAttribute('inert');document.getElementById('mapIntro').hidden=true")
        page.add_script_tag(content="const $=id=>document.getElementById(id);window.resizeWork=[];const map={getContainer:()=>$('map'),resize(){const e=this.getContainer();resizeWork.push([e.clientWidth,e.clientHeight]);}};"+logic+"\nnew ResizeObserver(queueAndroidMapResize).observe($('map'));syncAndroidMapResize();")
        page.wait_for_timeout(150);page.evaluate('resizeWork.length=0')
        page.set_viewport_size({'width':428,'height':930});page.wait_for_timeout(300)
        sizes=page.evaluate('resizeWork');actual=page.evaluate("[$('map').clientWidth,$('map').clientHeight]")
        assert sizes==[actual],(ua,sizes,actual)
        page.evaluate('resizeWork.length=0;queueAndroidMapResize();queueAndroidMapResize()');page.wait_for_timeout(100)
        assert page.evaluate('resizeWork.length')==0
        assert not page.evaluate("document.documentElement.classList.contains('browser-viewport')") and not errors,errors
        print('PASS: single resize to',actual,'with',ua,flush=True)
        page.close()
    browser.close()
