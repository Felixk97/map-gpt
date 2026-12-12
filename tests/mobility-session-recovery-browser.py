"""Bound stalled reroutes and keep spoken directions scoped to a fresh rider session."""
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
    errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.route('**/*',lambda r:r.abort());p.set_content('<div id="host"></div>')
    p.evaluate('''()=>{
      let t=Date.now(),seq=0,watch=0; Date.now=()=>t;
      window.advance=ms=>{t+=ms};window.timers=new Map();
      window.setTimeout=(cb,delay)=>{const id=++seq;timers.set(id,{cb,delay});return id};
      window.clearTimeout=id=>timers.delete(id);
      window.expire=id=>{const x=timers.get(id);timers.delete(id);x?.cb()};
      window.online=true;Object.defineProperty(navigator,'onLine',{get:()=>online});
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb,err){window.fix=cb;window.gpsError=err;return ++watch},clearWatch(){}}});
      window.fire=(x,age=0,accuracy=5)=>{t+=1000;window.fix({coords:{longitude:x,latitude:3.1,accuracy},timestamp:t-age})};
      window.utterances=[];window.cancels=0;window.synth={speaking:false,pending:false,speak(u){utterances.push(u);this.speaking=true},cancel(){cancels++;this.speaking=false;this.pending=false}};
      Object.defineProperty(window,'speechSynthesis',{value:synth});window.SpeechSynthesisUtterance=function(text){this.text=text};
    }''')
    for name in ('lanes','smart-tools','offline-nav','gps-recovery','mobility-guide','mobility-guide-ui'):
        p.add_script_tag(path=str(root/'assets'/f'{name}.js'))
    for mode in ('cycle','motorcycle'):
        p.evaluate('''mode=>{document.querySelector('#host').replaceChildren();window.requests=[];window.draws=[];window.utterances=[];window.cancels=0;window.synth.speaking=false;
        const route={mode,from:'A',to:'D',points:[[101.7,3.1],[101.701,3.1],[101.704,3.1]],steps:[{point:[101.701,3.1],instruction:'Turn left'}],target:[101.704,3.1],minutes:4};
        window.guide=MobilityGuideUI.mount(document.querySelector('#host'),route,{request:(point,signal)=>new Promise(resolve=>requests.push({point,signal,finish:()=>resolve({...route,points:[point,[101.703,3.1],[101.704,3.1]]})})),draw:r=>draws.push(r)});
        }''',mode)
        start=p.get_by_role('button',name='Start GPS guidance');stop=p.get_by_role('button',name='Stop GPS guidance');replan=p.get_by_role('button',name='Replan from current GPS')
        start.click();p.get_by_label('Speak upcoming maneuvers').check();p.evaluate('fire(101.7006)')
        assert p.evaluate('utterances.length')==1
        p.get_by_role('button',name='Repeat instruction').click();assert p.evaluate('utterances.length')==1
        replan.click();assert p.evaluate('requests.length')==1
        # Keep GPS fresh while the provider ignores its abort signal; expire the request timer alone.
        p.evaluate('''()=>{window.reqTimer=Math.max(...timers.keys());advance(6000);fire(101.70065);expire(reqTimer)}''')
        assert p.evaluate('requests[0].signal.aborted')
        assert not replan.is_disabled();assert 'timed out' in p.locator('[role=status]').inner_text()
        replan.click();assert p.evaluate('requests.length')==2
        p.evaluate('async()=>{requests[0].finish();await Promise.resolve()}');assert p.evaluate('draws.length')==0;assert replan.is_disabled()
        p.evaluate('async()=>{requests[1].finish();await Promise.resolve()}');assert p.evaluate('draws.length')==1
        assert p.evaluate('cancels')==1
        stop.click();start.click();p.evaluate('fire(101.7007)');replan.click();assert p.evaluate('requests.length')==3
        # GPS loss cancels ongoing speech and requests; delayed results cannot draw.
        p.evaluate('gpsError({code:2})');assert p.evaluate('requests[2].signal.aborted')
        p.evaluate('async()=>{requests[2].finish();await Promise.resolve()}');assert p.evaluate('draws.length')==1
        # Cached fixes may be recent enough to match but their remaining lifetime is shorter.
        p.evaluate('()=>{advance(13000);fire(101.7008,10000);advance(2000);fire(101.7008,10000)}')
        assert p.evaluate('[...timers.values()].some(t=>t.delay===5000)')
        stop.click();assert p.evaluate('timers.size')==0
    assert not errors,errors
    browser.close()
print('PASS: bounded replan, stale response rejection, retry reset, speech queue guard and GPS freshness in cycling and motorcycle.')
