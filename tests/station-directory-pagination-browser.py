"""Station list pagination preserves the rows a passenger is comparing."""
from pathlib import Path
import sys
import re
from playwright.sync_api import sync_playwright
from browser_config import browser_options

root=Path(__file__).resolve().parents[1]
if '--android-staged' in sys.argv:
    root=root/'android/app/build/generated/offlineAssets/workspace'
soup=re.sub(r"<script\b.*?</script>", "", (root/'stations.html').read_text(), flags=re.S)
with sync_playwright() as pw:
    browser=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':390,'height':844})
    page.set_default_timeout(5000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda route:route.abort())
    page.set_content(str(soup))
    for name in ('transit-guide.js','passenger-upgrades.js','station-directory-ui.js'):
        page.add_script_tag(path=str(root/'assets'/name))
    cards=page.locator('#results details')
    more=page.locator('#more')
    assert cards.count()==40 and more.is_visible()
    cards.nth(0).locator('summary').click()
    cards.nth(1).locator('summary').click()
    page.evaluate("window.firstResult=document.querySelector('#results details')")
    while more.is_visible():
        previous=cards.count()
        more.focus()
        more.press('Enter')
        assert previous<cards.count()<=previous+40
        assert page.evaluate('firstResult===document.querySelector("#results details")'), 'existing details cards were rebuilt'
        assert all(cards.nth(i).get_attribute('open') is not None for i in (0,1)), 'expanded comparison cards closed'
        assert page.evaluate("at=>document.activeElement===document.querySelectorAll('#results details summary')[at]",previous)
    page.locator('#search').fill('TRX')
    assert cards.count()==2 and not more.is_visible()
    assert page.evaluate('firstResult!==document.querySelector("#results details")')
    page.locator('#search').fill('')
    assert cards.count()==40 and more.is_visible()
    assert cards.first.get_attribute('open') is None
    assert not errors,errors
    browser.close()
print('PASS: Show more retains expanded stations, moves focus to new results, and resets pagination on a new search.')
