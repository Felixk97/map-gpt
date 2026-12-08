from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1];s=(root/'index.html').read_text();block=s[s.index('let locationEpoch=0;'):s.index('const selectedPlaces=')];geo=s[s.index('async function geocode(q,which)'):s.index('const ROUTE_COLORS=')]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':360,'height':640});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('''<style>.suggestions{position:absolute;display:none}.suggestions.show{display:block}</style><div class="app"><aside class="sidebar"><div class="autocomplete-wrap"><div class="field"><input id="from" value="My location"><button class="field-clear">×</button></div><div class="suggestions show"><div class="suggestion"><b>Jalan Test</b><small>Downloaded map</small></div></div></div></aside></div><script>const $=id=>document.getElementById(id);let activeMode='drive',userPos=[101,3],fromCoord=null,mapReady=false,selectedPlaces={from:null,to:null};let message='',pending=[];function status(s){message=s}function closeAllAutocomplete(){};Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition:(ok,fail,opts)=>pending.push({ok,fail,opts})}});function fix(lng,accuracy=10,age=0){pending.shift().ok({coords:{longitude:lng,latitude:3,accuracy},timestamp:Date.now()-age})}</script>''')
 p.add_script_tag(path=str(root/'assets/smart-tools.js'));p.add_script_tag(content=block+geo);p.add_style_tag(path=str(root/'assets/interface-v86.css'))
 assert p.locator('.suggestions').evaluate('(e)=>getComputedStyle(e).position')=='relative';assert p.locator('.suggestion').bounding_box()['height']>=44;assert p.locator('.field-clear').bounding_box()['width']>=44
 p.evaluate("window.result=geocode('My location','from');fix(101.7)");assert p.evaluate('result')['coord']==[101.7,3];
 assert p.evaluate("async()=>{let r=geocode('My location','from').catch(e=>e.message);fix(101.8,10,60000);return await r}").startswith('GPS inaccurate')
 assert p.evaluate("async()=>{let r=geocode('My location','from').catch(e=>e.message);fix(101.8,90);return await r}").startswith('GPS inaccurate')
 p.evaluate("window.loc=locate();$('from').value='New origin';fix(101.9)");p.evaluate('loc');assert p.input_value('#from')=='New origin'
 p.evaluate("window.loc=locate();fix(101.8)");p.evaluate('loc');assert p.input_value('#from')=='My location';assert p.evaluate('userPos')==[101.8,3];assert not errors,errors
 b.close()
print('RC107 mobile layout, fresh GPS, weak/stale fix rejection, and delayed locate protection passed')
