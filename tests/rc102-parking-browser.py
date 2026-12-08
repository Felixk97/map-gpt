"""Focused DOM tests of the RC102 parking and accessibility UI (no map or network)."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
import sys
root=Path(__file__).resolve().parents[1]
soup=BeautifulSoup((root/'index.html').read_text(),'html.parser')
# Use the actual parking settings markup and production CSS for the focused preview.
styles=''.join(str(x) for x in soup.find_all('style'))
markup=soup.find(id='smartTools');markup['open']=''
access=soup.find(id='wheelPreferences');access['open']=''
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox']);p=b.new_page(viewport={'width':390,'height':844});p.set_default_timeout(5000);errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.set_content('<meta name="viewport" content="width=device-width,initial-scale=1">'+styles+'<main style="max-width:100%;padding:12px">'+str(markup)+str(access)+'</main>')
 p.evaluate('''()=>{const memory={};window.memory=memory;window.clock=Date.now();Date.now=()=>clock;window.failStorage=false;Object.defineProperty(window,'localStorage',{value:{getItem:k=>memory[k]||null,setItem:(k,v)=>{if(failStorage)throw Error('full');memory[k]=v}}});window.timers=[];window.setInterval=(fn,ms)=>{timers.push({fn,ms});return timers.length};window.fixMode='good';Object.defineProperty(navigator,'geolocation',{value:{getCurrentPosition(ok,err){if(fixMode==='denied')err();else ok({timestamp:clock,coords:{longitude:101.7,latitude:3.1,accuracy:fixMode==='bad'?100:8}})}}});window.walkCalls=[];window.SmartHooks={active:()=>false,walk:(a,b,profile)=>walkCalls.push([a,b,profile]),destinationPoint:()=>null};}''')
 for f in ['smart-tools','smart-tools-ui','access-display-language']:p.add_script_tag(path=str(root/'assets'/f'{f}.js'))
 assert p.locator('#smartParkCoord').is_hidden();assert p.locator('#smartCarWheelRow').is_hidden();assert p.locator('#wheelIncline').is_hidden()
 p.locator('#smartParkFloor').fill('B2');p.locator('#smartParkBay').fill('C18');p.locator('#smartParkSave').click();assert 'Parking saved' in p.locator('#smartParkStatus').inner_text();assert 'B2 · C18' in p.locator('#smartParkingState').inner_text();assert p.locator('#smartParkFloor').input_value()=='';assert p.locator('#smartCarWheelRow').is_visible()
 # Stable control identity, keyboard focus and expanded coordinate disclosure during the timer tick.
 p.locator('#smartParkingState summary').click();find=p.get_by_role('button',name='Find my car (walking)');find.focus();p.evaluate('window.previousFind=document.querySelector(".parking-actions button");clock+=60000;timers.find(x=>x.ms===30000).fn()');assert p.evaluate('previousFind===document.querySelector(".parking-actions button")&&document.activeElement===previousFind');assert p.locator('#smartParkingState details').evaluate('(e)=>e.open');assert 'Parked 1 min' in p.locator('#smartParkingState').inner_text()
 p.locator('#smartCarWheel').check();find.click();assert p.evaluate('walkCalls.at(-1)[2]')=='wheelchair'
 p.once('dialog',lambda d:d.dismiss());p.locator('#smartParkSave').click();assert 'B2 · C18' in p.locator('#smartParkingState').inner_text()
 p.once('dialog',lambda d:d.dismiss());p.get_by_role('button',name='Delete parking record').click();assert 'B2 · C18' in p.locator('#smartParkingState').inner_text()
 p.evaluate('failStorage=true');p.once('dialog',lambda d:d.accept());p.get_by_role('button',name='Delete parking record').click();assert 'Could not delete' in p.locator('#smartParkStatus').inner_text();assert 'B2 · C18' in p.locator('#smartParkingState').inner_text();p.evaluate('failStorage=false')
 p.locator('#parkingExtras summary').click();p.locator('#smartParkCoord').fill('3.2,101.8');p.locator('#smartParkLabel').fill('Fixture car park');p.locator('#smartParkFloor').fill('L1');p.locator('#smartParkBay').fill('A12');p.locator('#smartParkExpiry').select_option('30');p.once('dialog',lambda d:d.accept());p.locator('#smartParkSave').click();assert 'Fixture car park' in p.locator('#smartParkingState').inner_text();assert '30 min' in p.locator('#smartParkingState').inner_text();assert p.locator('#smartParkCoord').input_value()=='';assert p.locator('#parkingExtras').evaluate('(e)=>!e.open')
 # Snapshot before the reminder expiry; optional fields remain collapsed.
 if len(sys.argv)>1:p.locator('#parkingTool').screenshot(path=sys.argv[1])
 p.evaluate('clock+=30*60000;timers.find(x=>x.ms===30000).fn()');assert 'Parking reminder due' in p.locator('#smartParkingState').inner_text();assert 'selected expiry has passed' in p.locator('#smartParkStatus').inner_text()
 p.once('dialog',lambda d:d.accept());p.get_by_role('button',name='Delete parking record').click();assert 'No saved parking location' in p.locator('#smartParkingState').inner_text();assert p.locator('#smartCarWheelRow').is_hidden()
 p.evaluate('fixMode="bad"');p.locator('#smartParkSave').click();assert 'inaccurate or stale' in p.locator('#smartParkStatus').inner_text();assert p.locator('#smartParkCoord').is_visible();assert 'No saved parking location' in p.locator('#smartParkingState').inner_text()
 p.locator('#wheelRestrictionsPanel summary').click();p.locator('#wheelIncline').select_option('6');p.locator('#accessDisplayLanguage').select_option('zh');assert p.locator('#wheelRestrictionsPanel summary').inner_text()=='轮椅路线限制';assert p.locator('#wheelIncline').input_value()=='6';p.locator('#wheelRestrictionsPanel summary').click();assert p.locator('#wheelIncline').is_hidden();p.locator('#accessDisplayLanguage').select_option('ms');assert p.locator('#wheelRestrictionsPanel summary').inner_text()=='Sekatan laluan kerusi roda';p.locator('#wheelRestrictionsPanel summary').click();assert p.locator('#wheelIncline').input_value()=='6';assert not errors,errors;b.close()
print('PASS: compact parking, GPS validation, stable timer/focus, wheelchair return, confirmation and storage failure, manual coordinates, reminder expiry, expandable translated restrictions')
