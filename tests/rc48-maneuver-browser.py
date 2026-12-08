from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
from bs4 import BeautifulSoup
root=Path(__file__).resolve().parents[1]
fixture='<html><body><style>canvas{width:100%;height:350px}</style>'+str(BeautifulSoup((root/'offline-area.html').read_text(),'html.parser').find(id='regionMapView'))+'</body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':1100,'height':900});p.set_default_timeout(12000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(fixture)
 for js in ['smart-tools','offline-area','regional-route','regional-rehearsal','regional-view']:p.add_script_tag(path=str(root/'assets'/f'{js}.js'))
 # In-memory worker fixture, using the actual engine and handler without network or origin dependency.
 worker='\n'.join((root/'assets'/f'{n}.js').read_text() for n in ['smart-tools','offline-area','regional-route'])+'\n'+(root/'assets/regional-route-worker.js').read_text().replace("importScripts('smart-tools.js','offline-area.js','regional-route.js');",'')
 p.evaluate('''code=>{const Original=Worker;window.workerCount=0;window.Worker=function(){workerCount++;const url=URL.createObjectURL(new Blob([code],{type:'text/javascript'}));const w=new Original(url);URL.revokeObjectURL(url);return w;};window.fetch=()=>{throw Error('Unexpected network')};}''',worker)
 p.evaluate('''()=>{let coords=Array.from({length:9},(_,i)=>[Number((101.7+i*.001).toFixed(6)),3.1]);let chunks=coords.slice(0,-1).map((p,i)=>({id:'s'+i,center:[(p[0]+coords[i+1][0])/2,3.1],size:500}));let areas=chunks.map((c,i)=>OfflineArea.normalize({elements:[{type:'way',id:i+1,nodes:[i+1,i+2],tags:{highway:'residential',name:'Road '+i},geometry:[coords[i],coords[i+1]].map(([lon,lat])=>({lon,lat}))},{type:'node',id:100+i,lon:coords[i][0],lat:coords[i][1],tags:{amenity:'clinic',name:i===0?'Start clinic':'Clinic '+i}},...(i===7?[{type:'node',id:999,lon:coords[8][0],lat:coords[8][1],tags:{amenity:'clinic',name:'End clinic'}}]:[])]},c.center,c.size,c.id));window.viewer=RegionalView.mount(document.querySelector('#regionMapView'),{pack:{name:'Eight sections',sourceDate:'2026-11-30',chunks},chunks,read:async c=>areas[Number(c.id.slice(1))]});}''')
 p.locator('#regionRouteTools summary').click()
 for name,button in [('Start clinic','#regionRouteStart'),('End clinic','#regionRouteEnd')]:
  p.locator('#regionQuery').fill(name);p.locator('#regionFind').click();p.locator('#regionResults button').first.click();p.locator(button).click()
 p.locator('#regionRouteCalculate').click();p.wait_for_function("document.querySelector('#regionRouteStatus').textContent.includes('km mapped roads')")
 assert p.locator('#regionSavedRoute').input_value()=='preview';assert p.evaluate('workerCount')==1
 # Stub local speech, not actual OS audio. Remote voice is deliberately first.
 p.evaluate("""()=>{window.spoken=[];window.cancels=0;Object.defineProperty(window,'speechSynthesis',{value:{getVoices:()=>[{lang:'en-US',localService:false},{lang:'en-GB',localService:true},{lang:'ms-MY',localService:true}],speak:u=>spoken.push({text:u.text,local:u.voice.localService,lang:u.lang}),cancel:()=>cancels++},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t;};}""")
 assert p.locator('#regionRehearsal').is_visible();assert not p.locator('#regionRehearsalVoice').is_checked()
 p.locator('#regionRehearsalStart').click();assert 'Mapped route starts' in p.locator('#regionRehearsalInstruction').inner_text();assert p.evaluate('spoken.length')==0;assert 'Road 1' in p.locator('#regionRehearsalUpcoming').inner_text();assert p.locator('#regionRehearsalLater li').count()==2;assert 'Road 2' in p.locator('#regionRehearsalLater li').first.inner_text()
 p.locator('#regionRehearsalVoice').check();assert p.evaluate('spoken.at(-1).local');assert 'Simulation only' in p.evaluate('spoken.at(-1).text')
 p.locator('#regionRehearsalNext').click();assert 'Step 2' in p.locator('#regionRehearsalStatus').inner_text();assert 'Road 1' in p.locator('#regionRehearsalInstruction').inner_text();assert p.locator('#regionRehearsalDiagram').is_visible();assert p.locator('#regionRehearsalBend').get_attribute('points')
 p.locator('#regionRehearsalLang').select_option('ms');assert 'Nama jalan' in p.locator('#regionRehearsalUpcoming').inner_text();p.locator('#regionRehearsalRepeat').click();assert p.evaluate('spoken.at(-1).lang')=='ms-MY'
 p.locator('#regionRehearsalLang').select_option('zh');p.locator('#regionRehearsalRepeat').click();assert 'No matching on-device voice' in p.locator('#regionRehearsalStatus').inner_text()
 p.locator('#regionRehearsalPlay').click();p.wait_for_function("document.querySelector('#regionRehearsalStatus').textContent.includes('Step 3') || document.querySelector('#regionRehearsalInstruction').textContent.includes('Road 2')")
 p.locator('#regionRehearsalStop').click();assert p.locator('#regionRehearsalStart').is_enabled();assert p.locator('#regionRehearsalNext').is_disabled();assert p.locator('#regionRehearsalDiagram').is_hidden();assert p.locator('#regionRehearsalUpcoming').inner_text()=='';assert p.locator('#regionRehearsalLater').is_hidden();assert p.locator('#regionRehearsalLater li').count()==0
 p.locator('#regionRehearsalStart').click();p.locator('#regionRehearsalPlay').click();p.locator('#regionRouteClear').click();assert p.locator('#regionRehearsal').is_hidden();assert p.locator('#regionSavedRoute').input_value()=='';assert p.locator('#regionRouteCalculate').is_disabled();assert not errors,errors
 b.close()
print('PASS: eight-section route worker, stationary rehearsal, progress, local-only speech stub, language fallback, play, stop and clear; synthetic roads; no network')
