from pathlib import Path
import sys
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];s=(p/'index.html').read_text();styles='\n'.join(re.findall(r'<style[^>]*>(.*?)</style>',s,re.S))+''.join((p/'assets'/x).read_text() for x in ['navigation-v19.css','design-v21.css','navigation-v30.css','interface-v86.css']);panel=re.search(r'<section id="lanePanel".*?</section>',s,re.S).group();bubble='<div id="navJunctionBubble" class="nav-junction-bubble" hidden aria-hidden="true"></div>'
html='<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+styles+'</style></head><body><div class="app"><aside class="sidebar"><input id="to" value="LifeCare Medical Centre"></aside><div class="map-wrap"><div id="map" class="map" style="background:#c7d3db"></div><button id="laneOpen" hidden>Nav</button>'+panel+bubble+'</div></div></body></html>'
js='''window.handlers={}; window.map={on:(e,f)=>handlers[e]=f,getZoom:()=>17,getContainer:()=>document.getElementById('map'),project:()=>({x:window.px??(innerWidth*.69),y:window.py??(innerHeight*.46)}),getLayer:()=>true,setLayoutProperty:()=>{},setPaintProperty:()=>{},getBearing:()=>0,getPitch:()=>0,resize:()=>{},easeTo:()=>{handlers.move?.()},fitBounds:()=>{}};window.RoadView={enabled:false,disable(){},update(){},hideSign(){}};window.RouteSignals={remaining:()=>[]};'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.evaluate(js)
 page.evaluate("""()=>{window.clock=Date.now();Date.now=()=>clock;window.spoken=[];window.starts=0;window.stops=0;window.requests=0;window.fail=false;Object.defineProperty(navigator,'geolocation',{value:{watchPosition(cb,err){window.fix=cb;window.fixError=err;starts++;return 9},clearWatch(){stops++}}});Object.defineProperty(window,'speechSynthesis',{value:{speaking:false,getVoices:()=>[],cancel(){},speak(u){spoken.push(u.text)}}});window.SpeechSynthesisUtterance=function(t){this.text=t};window.maplibregl={Marker:class{setLngLat(){return this}addTo(){return this}setRotation(){}remove(){}}};window.emit=(x,y,dt=4000,accuracy=8)=>{clock+=dt;fix({timestamp:clock,coords:{longitude:x,latitude:y,accuracy,speed:10}})};window.makeRoute=(x=101.7)=>{let c=[[x,3.1],[x,3.105],[x+.002,3.105]];return {provider:'Mapbox',duration:120,distance:800,geometry:{coordinates:c},legs:[{steps:[{name:'Jalan Kerinchi',maneuver:{location:c[1],type:'turn',modifier:'right'},intersections:[{location:c[1],lanes:[{indications:['straight'],valid:false},{indications:['right'],valid:true}]}]}]}]}};window.requestNavigationReroute=async (point,signal,isCurrent)=>{requests++;if(fail)throw Error('offline');if(!isCurrent())throw Error('cancelled');return makeRoute(point[0])}}""")
 for name in ['lanes.js','smart-tools.js','offline-nav.js','offline-area.js','offline-cues.js','offline-replan.js','navigation.js','gps-recovery.js','navigation-visuals.js','road-alerts.js','incidents.js','lane-ui.js']:page.add_script_tag(path=str(p/'assets'/name))
 page.evaluate("""()=>{Object.defineProperty(navigator,'onLine',{configurable:true,value:true});MarauderLanes.select(makeRoute());MarauderLanes.start();}""")
 page.evaluate('emit(101.7,3.1001)');assert 'GPS ±' in page.locator('#navGpsQuality').inner_text()
 hint=page.locator('#laneHint').inner_text();page.evaluate("fix({timestamp:clock-2000,coords:{longitude:101.7,latitude:3.1001,accuracy:100,speed:10}})");assert page.locator('#laneHint').inner_text()==hint
 page.evaluate('emit(101.7,3.1002,4000,100)');assert 'insufficient' in page.locator('#laneHint').inner_text()
 page.evaluate('emit(101.7,3.1002,4000,5)');assert 'consistent position' in page.locator('#laneHint').inner_text()
 page.evaluate('emit(101.7,3.1003,4000,5)');assert 'GPS guidance' in page.locator('#laneHint').inner_text()
 page.evaluate('clock-=60000;emit(101.7,3.1003,1000,5)');assert 'consistent position' in page.locator('#laneHint').inner_text()
 page.evaluate('emit(101.7,3.1004,1000,5)');assert 'GPS guidance' in page.locator('#laneHint').inner_text()
 page.locator('#laneClose').click();assert page.evaluate('starts===1 && stops===1')
 page.evaluate("""()=>{navigator.geolocation.watchPosition=()=>{throw Error('provider unavailable')};MarauderLanes.start();}""")
 assert 'Unable to start GPS' in page.locator('#laneHint').inner_text();assert page.locator('#laneGps').inner_text()=='Start GPS guidance'
 page.evaluate("""()=>{navigator.geolocation.watchPosition=(cb,err)=>{starts++;err({code:1});return 12};document.getElementById('laneGps').click();}""")
 assert 'permission denied' in page.locator('#laneHint').inner_text();assert page.locator('#laneGps').inner_text()=='Start GPS guidance';assert page.evaluate('starts===2&&stops===2')
 assert not errors,errors;b.close()
print('RC49 online GPS fixture: stale poor fix ignored, genuine poor fix pauses guidance, two recent fixes restore guidance')
