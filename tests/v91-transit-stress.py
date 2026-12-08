from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];s=(p/'index.html').read_text();panel=re.search(r'<section id="transitGuide".*?</section>',s,re.S).group();css=(p/'assets/transit-guide.css').read_text();html=f'<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>{css}body{{margin:0}}.map-wrap{{position:relative;height:95vh;background:#ddd}}</style></head><body><div class="map-wrap">{panel}</div><div id="results"></div></body></html>'
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.set_content(html)
 page.evaluate('''()=>{window.clock=Date.now();Date.now=()=>clock;window.started=0;window.cleared=0;window.spoken=[];Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb,err){window.fix=cb;window.fail=err;(window.oldFixes??=[]).push(cb);started++;return started},clearWatch(){cleared++}}});Object.defineProperty(window,'speechSynthesis',{value:{speaking:false,pending:false,getVoices:()=>[],cancel(){},speak(u){spoken.push(u.text)}}});window.SpeechSynthesisUtterance=function(t){this.text=t};window.emit=(x,y,dt=3500,accuracy=8)=>{clock+=dt;fix({timestamp:clock,coords:{longitude:x,latitude:y,accuracy}})};}''')
 for f in ['transit-guide.js','passenger-upgrades.js','transit-guide-ui.js']:page.add_script_tag(path=str(p/'assets'/f))
 page.evaluate('''()=>{let j={legs:[{kind:'rail',route:'MRT',from:'A',to:'C',direction:'C',stops:['A','B','C'],stopCoords:[[101,3],[101.01,3],[101.02,3]]}]};TransitGuide.attach(j,document.getElementById('results'),p=>window.replanned=p)}''')
 for cycle in range(30):
  page.get_by_text('Start journey & GPS reminders').click();assert page.evaluate('started')==cycle+1
  page.locator('#tgNext').click();assert page.locator('#tgTitle').inner_text()=='Get off at C'
  page.evaluate('emit(101.01,3,3500,8);emit(101.01,3,3500,8)')
  assert page.locator('#tgArrival').is_visible()
  page.locator('#tgStop').click();assert page.evaluate('cleared')==cycle+1;assert page.locator('#transitGuide').is_hidden()
  page.evaluate('oldFixes.at(-1)({timestamp:clock,coords:{longitude:101.02,latitude:3,accuracy:8}})');assert page.locator('#transitGuide').is_hidden()
 assert not errs,errs
 print('30 journey start/stop cycles: 30 GPS subscriptions, 30 cleared; stale callbacks ignored, no page errors')
 b.close()
