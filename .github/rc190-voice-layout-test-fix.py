"""Apply only the reviewed RC190 regression correction; never change app code."""
import hashlib
from pathlib import Path
import sys

path = Path(sys.argv[1]) / "android/tests/map-home-browser.py"
raw = path.read_bytes()
assert hashlib.sha256(raw).hexdigest() == "21cff8898eb65c809ead8be5d21a81a9f2f621e81502dfe1796a910f11603c81", "Unexpected original test"
source = raw.decode("utf-8")
old = """       button=voice_page.locator('#laneVoice')
       assert button.inner_text()=='No local voice',scenario"""
new = """       button=voice_page.locator('#laneVoice')
       more=voice_page.locator('#navDetails')
       assert button.is_hidden() and more.get_attribute('aria-expanded')=='false',scenario
       more.click()
       assert button.is_visible() and more.get_attribute('aria-expanded')=='true',scenario
       assert voice_page.locator('#laneReroute').is_visible(),scenario
       assert button.inner_text()=='No local voice',scenario"""
old_toggle = """       button.evaluate('(el)=>el.click()')
       assert button.inner_text()=='Voice off'
       assert button.get_attribute('aria-pressed')=='false'
       assert button.get_attribute('title')==''"""
new_toggle = """       button.click()
       assert button.inner_text()=='Voice off'
       assert button.get_attribute('aria-pressed')=='false'
       assert button.get_attribute('title')==''
       more.click()
       assert button.is_hidden() and more.get_attribute('aria-expanded')=='false',scenario"""
assert source.count(old) == 1 and source.count(old_toggle) == 1
source = source.replace(old,new).replace(old_toggle,new_toggle)
compile(source,str(path),"exec")
result = source.encode("utf-8")
assert hashlib.sha256(result).hexdigest() == "ac09ec2cfdf03f5867f2e8a79dd2a55bf27bd75c0c8c5b19cefb580faa4e191c", "Unexpected patched test"
path.write_bytes(result)
print("Applied RC190 test-only correction: More menu and real voice-button tap.")
