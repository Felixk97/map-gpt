"""Actual public layout styles and markup, with renderer/network scripts disabled.
Synthetic VisualViewport events exercise phone, tablet, landscape, zoom and native isolation.
"""
import re, pathlib
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=pathlib.Path(__file__).resolve().parents[1]
js=(root/'assets/platform-viewport.js').read_text()
def markup(path):
    source=path.read_text()
    source=re.sub(r'<script\b[^>]*>.*?</script>','',source,flags=re.I|re.S)
    def inline(m):
        href=re.search(r'href=["\']([^"\']+)',m.group())
        if not href:return ''
        css=path.parent/href.group(1).split('?')[0]
        return '<style>'+css.read_text()+'</style>' if css.is_file() else ''
    return re.sub(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>',inline,source,flags=re.I)
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,args=['--no-sandbox'],**browser_options())
    for width,height,touch,native in [(390,844,True,False),(320,568,True,False),(834,1194,True,False),(844,390,True,False),(1366,768,False,False),(390,844,True,True)]:
        ctx=b.new_context(viewport={'width':width,'height':height},has_touch=touch,is_mobile=touch,user_agent='Android MaraudersMapAndroid/183' if native else 'LayoutTest')
        page=ctx.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(5000)
        page.route('**/*',lambda route:route.abort())
        page.set_content(markup(root/'index.html'),wait_until='domcontentloaded',timeout=10000)
        page.evaluate('''()=>{const v=new EventTarget();v.height=innerHeight;v.scale=1;Object.defineProperty(window,'visualViewport',{value:v,configurable:true});}''')
        page.evaluate("document.querySelector('.app').classList.remove('map-starting');document.querySelector('.sidebar').removeAttribute('inert');document.getElementById('mapIntro').hidden=true")
        page.add_script_tag(content=js)
        if native:
            assert not page.evaluate("document.documentElement.classList.contains('browser-viewport')")
        else:
            page.wait_for_function("document.documentElement.style.getPropertyValue('--browser-visible-height')!==''")
            assert page.evaluate("document.querySelector('.app').getBoundingClientRect().bottom<=innerHeight+1")
            page.locator('#to').focus()
            smaller=max(180,height//2)
            page.evaluate('(h)=>{visualViewport.height=h;visualViewport.dispatchEvent(new Event("resize"));}',smaller)
            if touch:
                page.wait_for_function("document.querySelector('.app').classList.contains('browser-search-focus')")
                rect=page.locator('#to').bounding_box();assert rect and rect['y']>=0 and rect['y']+rect['height']<=smaller+1,(width,height,rect,smaller)
                assert page.evaluate("getComputedStyle(document.getElementById('to')).fontSize==='16px'")
                # Pinch must not change the keyboard layout or resize the app.
                before=page.evaluate("document.documentElement.style.getPropertyValue('--browser-visible-height')")
                page.evaluate('visualViewport.scale=1.6;visualViewport.height=100;visualViewport.dispatchEvent(new Event("resize"))');page.wait_for_timeout(100)
                assert page.evaluate("document.documentElement.style.getPropertyValue('--browser-visible-height')")==before
            else:
                assert not page.evaluate("document.querySelector('.app').classList.contains('browser-search-focus')")
            page.evaluate('document.activeElement.blur();visualViewport.scale=1;visualViewport.height=innerHeight;visualViewport.dispatchEvent(new Event("resize"))')
            page.wait_for_function("!document.querySelector('.app').classList.contains('browser-search-focus')")
            page.wait_for_function("document.documentElement.style.getPropertyValue('--browser-visible-height')===innerHeight+'px'")
        assert not errors,errors
        print('PASS',width,height,'touch',touch,'native',native,flush=True);ctx.close()
    b.close()
