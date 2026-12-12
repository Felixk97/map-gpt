"""Late same-profile routes must still start near the rider's latest fix."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
from browser_config import browser_options

root=Path(__file__).resolve().parents[1]
if '--android-staged' in sys.argv:
    root=root/'android/app/build/generated/offlineAssets/workspace/home'
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':390,'height':844})
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.route('**/*',lambda r:r.abort())
    p.set_content('<div id="host"></div>')
    p.evaluate("""()=>{
      let t=Date.now();Date.now=()=>t;
      Object.defineProperty(navigator,'onLine',{value:true});
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 7;},clearWatch(){}}});
      window.fire=x=>{t+=3000;window.fix({coords:{longitude:x,latitude:3.1,accuracy:5},timestamp:t});};
    }""")
    for name in ('lanes','smart-tools','offline-nav','gps-recovery','mobility-guide','mobility-guide-ui'):
        p.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    for mode in ('cycle','motorcycle'):
        p.evaluate("""mode=>{
          document.querySelector('#host').replaceChildren();
          window.draws=[];window.requests=[];
          const b=[101.701,3.1],c=[101.702,3.1],d=[101.704,3.1];
          const route={mode,from:'A',to:'D',points:[[101.7,3.1],b,c,d],steps:[{point:c,instruction:'Continue'}],target:d,minutes:4};
          window.guide=MobilityGuideUI.mount(document.querySelector('#host'),route,
            {request:point=>new Promise(resolve=>requests.push({point,finish:()=>resolve({...route,points:[point,[101.703,3.1],d]})})),draw:r=>draws.push(r)});
        }""",mode)
        p.get_by_role('button',name='Start GPS guidance').click()
        p.evaluate('()=>{fire(101.7002);fire(101.7002);}')
        replan=p.get_by_role('button',name='Replan from current GPS')
        replan.click()
        assert p.evaluate('requests.length')==1
        p.evaluate("async()=>{fire(101.7015);fire(101.7015);requests[0].finish();await Promise.resolve();}")
        assert p.evaluate("draws.length===0 && guide.getRoute().points[0][0]===101.7"), f'{mode}: accepted a route from an obsolete GPS origin'
        assert 'GPS moved' in p.locator('[role=status]').inner_text()
        replan.click()
        assert p.evaluate('requests.length===2 && requests[1].point[0]===101.7015')
        p.evaluate("async()=>{fire(101.70155);requests[1].finish();await Promise.resolve();}")
        assert p.evaluate("draws.length===1 && guide.getRoute().points[0][0]===101.7015")
        p.get_by_role('button',name='Stop GPS guidance').click()
    assert not errors,errors
    browser.close()
print('PASS: cycling and motorcycle ignore a stale-origin replan and accept an explicit fresh retry.')
