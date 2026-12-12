"""Test real staged controller permission clicks across native release UAs, no renderer or OS required."""
from pathlib import Path
import sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
home=root/'android/app/build/generated/offlineAssets/workspace/home'
js=(home/'assets/android-map-home.js').read_text()
html='''<!doctype html><html><body><div class="app"><div class="map-wrap"><button id="locate">Locate</button></div><aside class="sidebar"><input id="from"><input id="to"><button id="androidGpsStart">Use GPS</button></aside></div><p id="status"></p><p id="androidLocationNotice" hidden></p><p id="androidGpsStatus"></p><p id="androidConnection" hidden></p><div id="mapRetry" hidden></div><script>window.activeMode='drive';window.routeEpoch=0;window.locationEpoch=0;window.mapReady=true;window.SmartHooks={active:()=>false};window.locates=0;window.locate=()=>locates++;window.browserClicks=0;document.getElementById('locate').addEventListener('click',()=>browserClicks++);</script></body></html>'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for ua,native in [('Android MaraudersMapAndroid/183',True),('Android MaraudersMapAndroid/184',True),('Android MaraudersMapAndroid/185',True),('Android MaraudersMapAndroid/186',True),('Android MaraudersMapAndroid/188',True),('Android MaraudersMapAndroid/200',True),('Android Chrome',False),('iPhone Safari',False)]:
  page=b.new_page(user_agent=ua,viewport={'width':390,'height':844});requests=[];errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.set_content(html)
  page.add_script_tag(content='var module={exports:{}};'+js+"\nwindow.permissionRequests=[];window.AndroidMapHome=module.exports.mount({document,navigator,SmartHooks,innerHeight,visualViewport,location:{assign:path=>permissionRequests.push(Number(new URL(path,'https://jalantuju.netlify.app').searchParams.get('request')))},addEventListener:window.addEventListener.bind(window),dispatchEvent:window.dispatchEvent.bind(window),matchMedia:window.matchMedia.bind(window),requestAnimationFrame:window.requestAnimationFrame.bind(window),setTimeout:window.setTimeout.bind(window)});")
  page.evaluate('AndroidMapHome.connection(true)');page.locator('#locate').click()
  requests=page.evaluate('permissionRequests')
  if native:
   for i in range(100):
    requests=page.evaluate('permissionRequests')
    if requests:break
    page.wait_for_timeout(20)
   assert len(requests)==1,(ua,requests,errors)
   token=requests[0];assert page.locator('#locate').is_disabled()
   page.evaluate('(t)=>AndroidMapHome.locationPermissionResult(t+1,true)',token)
   assert page.evaluate('locates===0&&browserClicks===0') and page.locator('#locate').is_disabled()
   page.evaluate('(t)=>AndroidMapHome.locationPermissionResult(t,false,"Denied")',token)
   assert page.locator('#locate').is_enabled() and page.locator('#status').inner_text()=='Denied'
   page.locator('#locate').click()
   for i in range(100):
    requests=page.evaluate('permissionRequests')
    if len(requests)>=2:break
    page.wait_for_timeout(20)
   assert len(requests)==2 and requests[1]>token,(ua,requests)
   page.evaluate('(t)=>AndroidMapHome.locationPermissionResult(t,true)',requests[1])
   assert page.evaluate('locates===1&&browserClicks===0') and page.locator('#locate').is_enabled()
  else:
   assert requests==[] and page.evaluate('browserClicks===1&&locates===0'),(ua,requests)
  assert not errors,(ua,errors)
  print('PASS:',ua,'native handshake' if native else 'browser path',flush=True);page.close()
 b.close()
