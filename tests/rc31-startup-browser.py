"""Browser fixture exercising actual homepage startup functions with a simulated map engine and actual canvas pixels."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]; html=(root/'index.html').read_text(); soup=BeautifulSoup(html,'html.parser')
code=html[html.index('let mapReady=false'):html.index('function mapStartupFailed(')]
mock='''const $=id=>document.getElementById(id);let map,center=[101.6869,3.139],networkVisible=false,is3d=false;function status(t){$('status').textContent=t}function bindWeatherMap(){}function setBuildings(){}function showRailNetwork(){}window.SmartHooks={active:()=>false};class MockMap{constructor(o){this.options=o;this.sources={openmaptiles:{}};this.layers=[{id:'road',type:'line',source:'openmaptiles'},{id:'buildings',type:'fill-extrusion',source:'openmaptiles'}];this.events={};this.features=[];const canvas=document.createElement('canvas');canvas.width=canvas.height=256;canvas.style.cssText='width:100%;height:100%';$('map').append(canvas);this.getCanvas=()=>canvas;}on(n,f){(this.events[n]??=[]).push(f)}fire(n,e={}){for(const f of this.events[n]||[])f(e)}addControl(control){this.control=control;}resize(){}getLayer(id){return this.layers.find(x=>x.id===id)}getSource(id){return this.sources[id]}getStyle(){return {layers:this.layers}}queryRenderedFeatures(){return this.features}addLayer(l){this.layers.push(l)}setLayoutProperty(id,k,v){const l=this.getLayer(id);l.layout={...l.layout,[k]:v}}triggerRepaint(){}}window.maplibregl={Map:MockMap,NavigationControl:class{constructor(options){this.options=options}}};'''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for width,height in [(1366,820),(390,844)]:
  page=b.new_page(viewport={'width':width,'height':height});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.route('**/*',lambda r:r.abort());page.set_content('<html><body><div class="app map-starting"><aside class="sidebar"><h1>MARAUDER’S MAP</h1><button id="toggle3d">3D</button><button id="tilt">Tilt</button><button id="mapBasicSwitch">Basic</button></aside><div class="map-wrap"><div id="map" class="map"></div><div id="status"></div>'+str(soup.find(id='mapProgress'))+str(soup.find(id='mapAvailability'))+'</div></div></body></html>');
  for sty in soup.find_all('style')[:2]:page.add_style_tag(content=sty.get_text())
  page.add_style_tag(path=str(root/'assets/interface-v86.css'));page.add_style_tag(content='.app{height:100vh;display:grid;grid-template-columns: minmax(0,32%) 1fr}.map-wrap{position:relative;min-height:0}.map{position:absolute;inset:0}@media(max-width:760px){.app{grid-template-columns:1fr;grid-template-rows:36fr 64fr}}')
  page.add_script_tag(path=str(root/'assets/map-health.js'));page.add_script_tag(content=mock+code+';initMap();');
  assert page.locator('.sidebar').is_visible();assert page.locator('#mapAvailability').is_visible();assert page.locator('#mapAvailability').bounding_box()['width']<=360.5;assert page.locator('.availability-actions a[href="./offline-area.html"]').is_visible()
  assert page.evaluate("map.options.style==='https://tiles.openfreemap.org/styles/liberty'")
  page.evaluate("map.fire('load');map.features=[{}];map.fire('render')")
  assert page.locator('#mapAvailability').is_visible();assert page.locator('.sidebar').evaluate('e=>e.inert');assert page.locator('#toggle3d').is_disabled()
  page.evaluate("let ctx=map.getCanvas().getContext('2d');for(let i=0;i<16;i++){ctx.fillStyle=`rgb(${i*16},${255-i*16},64)`;ctx.fillRect(i*16,0,16,256)};map.fire('render')")
  assert page.locator('#mapAvailability').is_hidden();assert page.locator('.sidebar').evaluate('e=>!e.inert');assert page.locator('#toggle3d').is_enabled()
  assert page.evaluate("map.getLayer('buildings').layout.visibility==='none' && map.getLayer('my-3d-buildings').layout.visibility==='none' && map.control.options.showZoom===false")
  assert not errors,errors;page.close()
 b.close();print('PASS: desktop and mobile native startup, blank-frame rejection, visible canvas handoff, default 2D and single zoom control (mock map engine)')
