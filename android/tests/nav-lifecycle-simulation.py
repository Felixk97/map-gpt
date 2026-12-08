"""Test staged saved-route UI with mock storage and GPS; no WebView or provider calls."""
from pathlib import Path
import re,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
assets=root/'android/app/build/generated/offlineAssets/workspace'
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    html=(assets/'offline-nav.html').read_text();page.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S))
    page.evaluate('''()=>{const ls={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>ls[k]||null,setItem:(k,v)=>ls[k]=v,removeItem:k=>delete ls[k]}});Object.defineProperty(window,'sessionStorage',{value:{getItem:()=>null,removeItem(){}}});window.gpsStarts=0;window.gpsStops=0;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(ok){gpsStarts++;window.fix=ok;return 1},clearWatch(){gpsStops++}}});Object.defineProperty(navigator,'onLine',{get:()=>false});Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[],cancel(){},addEventListener(){}}});history.replaceState=(a,b,url)=>window.reviewURL=url;}''')
    for script in re.findall(r'<script src="\./([^\"]+)"',html):
        if script=='assets/offline-nav-ui.js':
            saved=page.evaluate("OfflineNav.save(localStorage,{mode:'drive',from:'Test start',to:'Test end',points:[[101.7,3.1],[101.701,3.101]],target:[101.701,3.101],steps:[]}).id")
            # Only inject the initial review hash in this about:blank mock; route logic is unchanged.
            text=(assets/script).read_text().replace('location.hash',repr('#open='+saved));page.add_script_tag(content=text)
        else:page.add_script_tag(path=str(assets/script))
    assert page.locator('#routeDetail').is_visible(),errors
    assert page.evaluate('reviewURL').endswith('#open='+saved)
    page.locator('#gpsStart').click();assert page.evaluate('gpsStarts')==1
    page.evaluate("window.lateFix=fix;window.dispatchEvent(new Event('marauder-native-pause'))")
    assert page.evaluate('gpsStops')==1
    assert 'GPS paused' in page.locator('#gpsStatus').inner_text()
    page.evaluate("lateFix({coords:{longitude:101.7,latitude:3.1,accuracy:8,speed:4,heading:90},timestamp:Date.now()});window.dispatchEvent(new Event('marauder-native-resume'))")
    assert page.evaluate('gpsStarts')==1 and page.locator('#gpsStart').is_enabled()
    page.locator('#routeClose').click();assert not page.evaluate('reviewURL').endswith('#open='+saved)
    assert not errors,errors;browser.close()
print('PASS: saved route review, explicit GPS restart after pause, stale callback rejection and clear review on close (mock browser).')
