"""Exercise the actual public/staged navigation markup, styling and junction state; no live GPS/map provider."""
from pathlib import Path
import re,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
home=root/'android/app/build/generated/offlineAssets/workspace/home'

def fixture(base):
    source=(base/'index.html').read_text()
    panel=re.search(r'<section id="lanePanel".*?</section>',source,re.S).group()
    head=source.split('</head>',1)[0]
    head=re.sub(r'<script\b[^>]*>.*?</script>','',head,flags=re.I|re.S)
    def inline(m):
        href=re.search(r'href=["\']([^"\']+)',m.group());css=base/href.group(1).split('?')[0] if href else None
        return '<style>'+css.read_text()+'</style>' if css and css.is_file() else ''
    head=re.sub(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>',inline,head,flags=re.I)
    js=(base/'assets/lane-ui.js').read_text();logic=js[js.index(' function setJunctionExpanded('):js.index(" $('laneVoice').textContent",js.index(' function drawJunction('))]
    return head+'</head><body><div class="app nav-active"><aside class="sidebar"><div class="brand"></div></aside><div class="map-wrap"><div id="map" style="position:absolute;inset:0;background:#dce7de"></div>'+panel+'</div></div></body></html>',logic
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    for base in [root,home]:
        html,logic=fixture(base)
        for w,h in [(390,810),(320,640),(844,390),(1280,800)]:
            page=browser.new_page(viewport={'width':w,'height':h},is_mobile=w<900,has_touch=w<900);errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());page.set_content(html,wait_until='domcontentloaded');page.add_script_tag(path=str(root/'assets/emergency-ui.js'));page.add_script_tag(path=str(root/'assets/navigation-visuals.js'))
            page.add_script_tag(content="""const $=id=>document.getElementById(id);let diagram=true,watch=1,progress=50,lastSpeedKmh=0,idx={},junctionKey=null;const LaneGuide={},NavAssist={junction:()=>({path:[[120,150],[120,83],[214,83]]})};function updateBubble(){};"""+logic+"""\nconst turn={offset:100,end:120,lanes:[],title:'Turn right'};window.testTurn=turn;drawJunction(turn,50);$('lanePanel').hidden=false;$('laneDistance').textContent='50 m';$('laneRoad').textContent='Turn right onto Jalan Jejaka 2';$('navMode').textContent='GPS NAVIGATION';$('navSource').textContent='TomTom';$('navManeuver').append(NavVisuals.maneuver(turn));$('navNextTurn').hidden=false;$('navNextText').textContent='Then in 120 m · Turn right';$('navNextArrow').append(NavVisuals.maneuver(turn));$('navDestination').textContent='KLCC, Kuala Lumpur';$('navArrival').textContent='ETA ~10:59 pm';$('navDuration').textContent='25 min';$('navDistance').textContent='6.6 km';$('navToll').textContent='RM 0 est.';$('laneGps').textContent='Stop guidance';$('laneHint').textContent='GPS guidance · Obey road signs and markings.';$('navGpsQuality').hidden=false;$('navGpsQuality').textContent='GPS ±8 m';$('navSpeed').textContent='0';$('navDetails').onclick=()=>{let open=$('navExtra').hidden;$('navExtra').hidden=!open;$('navDetails').setAttribute('aria-expanded',String(open));$('navDetails').textContent=open?'Less':'More';};""")
            box=page.locator('#junctionView');toggle=box.locator('button');initial=box.bounding_box();assert initial and initial['width']<=145,(base,w,h,initial)
            assert page.locator('#junctionView > svg').bounding_box()['height']<=81
            stop=page.locator('#laneGps');sos=page.locator('#lanePanel .em-trigger');assert stop.bounding_box()['height']>=44 and sos.bounding_box()['height']>=44
            assert sos.get_attribute('href')=='tel:999';assert page.evaluate("['laneGps','navDetails'].every(id=>{let e=$(id),r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))})");assert page.locator('#laneVoice').is_hidden() and page.locator('#laneReroute').is_hidden()
            top=page.locator('.nav-top').bounding_box();bottom=page.locator('.nav-bottom').bounding_box()
            # actual pixel footprints: compact junction counts only its own width, not blank transparent space
            cover=page.evaluate("""()=>{let area=0;for(let e of document.querySelectorAll('#lanePanel .nav-top > *,#lanePanel .nav-bottom,#lanePanel .nav-mobile-left,#lanePanel .nav-mobile-right')){let r=e.getBoundingClientRect();area+=Math.max(0,r.width)*Math.max(0,r.height)}return area/(innerWidth*innerHeight)}""")
            print(base.name,w,h,'junction',round(initial['width']),round(initial['height']),'top',round(top['height']),'ETA',round(bottom['height']),'overlay',round(cover*100),'%',flush=True)
            if w<h:assert top['y']+top['height']<bottom['y'],(top,bottom);assert bottom['height']<=h*.31;assert cover<.65,cover
            toggle.click();assert toggle.get_attribute('aria-expanded')=='true';assert box.bounding_box()['width']>=initial['width'];toggle.click();assert toggle.get_attribute('aria-expanded')=='false'
            toggle.click();page.evaluate('drawJunction({...testTurn,offset:200,end:220},100)');assert box.get_attribute('data-expanded')=='false';page.evaluate('drawJunction(testTurn,300)');assert box.is_hidden();page.evaluate('drawJunction(testTurn,50)');assert box.is_visible();page.evaluate('progress=140;drawJunction(testTurn,0)');assert box.is_hidden()
            page.locator('#navDetails').click();assert page.locator('#laneVoice').is_visible() and page.locator('#laneReroute').is_visible();page.locator('#navDetails').click();assert page.locator('#navExtra').is_hidden()
            page.evaluate("$('navSpeedWarning').hidden=false;$('navSpeedWarning').textContent='Reduce speed safely';$('navConnection').hidden=false;$('navConnection').textContent='Offline · current route retained';")
            assert page.locator('#navSpeedWarning').is_visible() and page.locator('#navConnection').is_visible();assert page.evaluate("['navSpeedWarning','navConnection'].every(id=>{let e=$(id),r=e.getBoundingClientRect(),b=document.querySelector('.nav-bottom').getBoundingClientRect();return r.top>=b.top-1&&r.bottom<=b.bottom+1})");assert not errors,errors
            page.close()
    browser.close()
print('PASS: compact navigation, explicit junction expansion, automatic reset and disappearance, SOS/stop and warning retention, More controls on public and staged Android layouts')
