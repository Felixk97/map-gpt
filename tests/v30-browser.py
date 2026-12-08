from pathlib import Path
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options
p=Path(__file__).resolve().parents[1];s=(p/'index.html').read_text();styles='\n'.join(re.findall(r'<style[^>]*>(.*?)</style>',s,re.S))+''.join((p/'assets'/x).read_text() for x in ['navigation-v19.css','design-v21.css','navigation-v30.css']);panel=re.search(r'<section id="lanePanel".*?</section>',s,re.S).group();bubble='<div id="navJunctionBubble" class="nav-junction-bubble" hidden aria-hidden="true"></div>'
html='<html><head><meta name="viewport" content="width=device-width, initial-scale=1"><style>'+styles+'</style></head><body><div class="app"><aside class="sidebar"><input id="to" value="LifeCare Medical Centre"></aside><div class="map-wrap"><div id="map" class="map" style="background:#c7d3db"></div><button id="laneOpen" hidden>Nav</button>'+panel+bubble+'</div></div></body></html>'
js='''window.handlers={}; window.map={on:(e,f)=>handlers[e]=f,getZoom:()=>17,getContainer:()=>document.getElementById('map'),project:()=>({x:window.px??(innerWidth*.69),y:window.py??(innerHeight*.46)}),getLayer:()=>true,setLayoutProperty:()=>{},setPaintProperty:()=>{},getBearing:()=>0,getPitch:()=>0,resize:()=>{},easeTo:()=>{handlers.move?.()},fitBounds:()=>{}};window.RoadView={enabled:false,disable(){},update(){},hideSign(){}};window.RouteSignals={remaining:()=>[]};'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);
 for w,h in [(390,844),(360,640),(320,568),(844,390),(1366,768),(820,1180)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);page.evaluate(js)
  for name in ['lanes.js','navigation.js','navigation-visuals.js','lane-ui.js']:page.add_script_tag(path=str(p/'assets'/name))
  page.evaluate('''()=>{let c=[[101.7,3.1],[101.7,3.102],[101.702,3.102]]; window.routeFixture={provider:'Mapbox',duration:780,distance:8400,geometry:{coordinates:c},legs:[{steps:[{name:'Jalan Kerinchi',maneuver:{location:c[1],type:'turn',modifier:'right'},intersections:[{location:c[1],lanes:[{indications:['straight'],valid:false},{indications:['straight'],valid:false},{indications:['right'],valid:true}]}]}]}]};MarauderLanes.select(routeFixture);document.getElementById('laneOpen').click();}''');page.wait_for_timeout(150)
  result=page.evaluate('''()=>{let a=document.querySelector('.nav-top').getBoundingClientRect(),b=document.querySelector('.nav-bottom').getBoundingClientRect(),m=document.querySelector('.map-wrap').getBoundingClientRect();return {top:a.toJSON(),bottom:b.toJSON(),map:m.toJSON(),lanes:document.querySelectorAll('#laneStrip .lane-cell').length,bubble:!document.getElementById('navJunctionBubble').hidden,arrival:document.getElementById('navArrival').textContent,scroll:document.documentElement.scrollWidth}}''')
  assert result['lanes']==3 and result['arrival'].startswith('ETA ') and result['scroll']<=w and not errors,(w,h,result,errors)
  assert result['top']['bottom']<result['bottom']['top'] and result['bottom']['bottom']<=h+1,(w,h,result)
  # Move marker to offscreen then restore; close cleans up.
  page.evaluate('window.px=-100;handlers.move()');assert page.locator('#navJunctionBubble').is_hidden();page.evaluate('window.px=innerWidth*.5;window.py=innerHeight*.46;handlers.move()');
  print(w,h,'gap',round(result['bottom']['top']-result['top']['bottom']),'bubble visible',result['bubble'],'errors',errors)
  if w<=390:assert page.locator('#navJunctionBubble').is_visible(),(w,h,'central bubble')
  page.locator('#laneClose').click();assert page.locator('#navJunctionBubble').is_hidden();assert not page.locator('.app').evaluate("e=>e.classList.contains('nav-active')")
  page.evaluate('''()=>{routeFixture.legs[0].steps[0].intersections=[];MarauderLanes.select(routeFixture);document.getElementById('laneOpen').click()}''');page.wait_for_timeout(60);assert page.locator('#navJunctionBubble').is_hidden();assert page.locator('#laneStrip .lane-cell').count()==0;assert not errors;page.close()
 b.close()
