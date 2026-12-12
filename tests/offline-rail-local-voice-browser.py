"""Offline rail speech uses only eligible synthetic on-device voices."""
from pathlib import Path
import re
import sys
from playwright.sync_api import sync_playwright
from browser_config import browser_options

root=Path(__file__).resolve().parents[1]
if '--android-staged' in sys.argv:
    root=root/'android/app/build/generated/offlineAssets/workspace'
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    p=browser.new_page(viewport={'width':390,'height':844})
    p.set_default_timeout(5000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    p.route('**/*',lambda route:route.abort())
    p.set_content(re.sub(r'<script\b[^>]*>.*?</script>','',(root/'offline-rail.html').read_text(),flags=re.S))
    p.add_style_tag(path=str(root/'assets/offline-nav.css'))
    p.evaluate("""()=>{
      let time=Date.now();Date.now=()=>time;
      Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb){window.fix=cb;return 7;},clearWatch(){}}});
      window.send=(coord)=>{time+=3000;window.fix({coords:{longitude:coord[0],latitude:coord[1],accuracy:10},timestamp:time});};
      window.voices=[{name:'Cloud Female',lang:'en-MY',localService:false},{name:'Unlabelled',lang:'en-US'},{name:'Local Malay',lang:'ms-MY',localService:true}];
      window.sayCalls=[];window.cancelCalls=0;
      const synth=Object.assign(new EventTarget(),{getVoices:()=>voices,speaking:false,pending:false,
        speak(u){sayCalls.push(u);this.speaking=true;},cancel(){cancelCalls++;this.speaking=false;this.pending=false;}});
      Object.defineProperty(window,'speechSynthesis',{value:synth});
      Object.defineProperty(window,'SpeechSynthesisUtterance',{value:class{constructor(text){this.text=text;}}});
    }""")
    for name in ('rail-backup.js','ktm-offline.js','transit-guide.js','rapid-fares.js','fare-data.js','workbook-fares.js','journey-fares.js','offline-rail-details.js','offline-rail-ui.js'):
        p.add_script_tag(path=str(root/'assets'/name))
    p.evaluate("""()=>{window.line=RailBackup.lines.find(l=>l.id==='KGL');
        document.getElementById('railFrom').value=line.stops[5].id;
        document.getElementById('railTo').value=line.stops[7].id;}""")
    p.locator('#railPlan').click()
    p.get_by_role('button',name='Start guidance').click()
    p.get_by_role('button',name='Voice off').click()
    p.get_by_role('button',name='I have boarded').click()
    p.get_by_role('button',name='Enable GPS').click()
    p.evaluate("()=>{send(line.stops[6].coord);send(line.stops[6].coord);}")
    assert 'Approaching' in p.locator('.rail-guide-alert').inner_text()
    assert p.evaluate('sayCalls.length')==0, 'default speech was used instead of leaving the alert on screen'
    assert 'No on-device English voice' in p.locator('.rail-voice-status').inner_text()
    p.evaluate("""()=>{voices.push({name:'Local Male',lang:'en-GB',localService:true},{name:'Local Female',lang:'en-MY',localService:true});speechSynthesis.dispatchEvent(new Event('voiceschanged'));}""")
    assert not p.locator('.rail-voice-status').is_visible()
    p.evaluate("()=>{send(line.stops[7].coord);send(line.stops[7].coord);}")
    assert 'Near' in p.locator('.rail-guide-alert').inner_text()
    assert p.evaluate("sayCalls.length===1 && sayCalls[0].voice.name==='Local Female' && sayCalls[0].lang==='en-MY' && sayCalls[0].volume===0.8")
    p.get_by_role('button',name='Voice on').click()
    assert p.evaluate('cancelCalls===1 && !speechSynthesis.speaking')
    p.evaluate('speechSynthesis.speaking=true')
    p.get_by_role('button',name='Voice off').click()
    p.evaluate("()=>{send(line.stops[8].coord);send(line.stops[8].coord);}")
    assert 'Possible missed station' in p.locator('.rail-guide-alert').inner_text()
    assert p.evaluate('sayCalls.length===1 && cancelCalls===1')
    p.get_by_role('button',name='End guidance').click()
    assert p.evaluate('speechSynthesis.speaking && cancelCalls===1')
    assert not errors,errors
    browser.close()
print('PASS: offline rail skips remote/default speech, uses a matching installed voice at 80%, and preserves visible alerts.')
