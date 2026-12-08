"""Real DOM localization test using exact panel markup and production script; no map/network needed."""
from pathlib import Path
import re
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text()
panel=str(BeautifulSoup(html,'html.parser').find(id='wheelPreferences'))
wheel=re.search(r'<button[^>]+id="wheelRouteBtn"[^>]*>.*?</button>',html).group()
js=(root/'assets/access-display-language.js').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.set_content('<html><body>'+wheel+panel+'<script>Object.defineProperty(window,"localStorage",{value:{getItem:k=>window.savedLang??null,setItem:(k,v)=>window.savedLang=v}})</script><script>'+js+'</script></body></html>')
 page.locator('#wheelPreferences > summary').click()
 page.locator('#wheelRestrictionsPanel > summary').click();page.locator('#wheelIncline').select_option('6');page.locator('#wheelWidth').select_option('1.2');page.locator('#walkPreset').select_option('wheelchair')
 page.evaluate("AccessDisplay.setStatus('appliedWheelchair')")
 for lang,title,button in [('ms','Keutamaan laluan mesra OKU','Kerusi roda'),('zh','无障碍路线偏好','轮椅'),('en','Accessible route preferences','Wheelchair')]:
  page.locator('#accessDisplayLanguage').select_option(lang)
  assert page.locator('#wheelPreferences > summary').inner_text()==title
  assert page.locator('#wheelRouteBtn').inner_text()==button
  assert page.locator('#wheelIncline').input_value()=='6'
  assert page.locator('#wheelWidth').input_value()=='1.2'
  assert page.locator('#walkPreset').input_value()=='wheelchair'
  assert page.locator('#wheelPreferences').evaluate('(e)=>e.open')
  assert page.evaluate('window.savedLang')==lang
  assert page.locator('#walkPresetStatus').inner_text()==page.evaluate("AccessDisplay.setStatus('appliedWheelchair');document.getElementById('walkPresetStatus').textContent")
 assert not errors,errors
 b.close()
print('PASS: English, Malay and Chinese panel language, button, persistence and unchanged routing selections')
