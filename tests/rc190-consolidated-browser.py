"""RC190 shared search locality, bounded cache, and camera-bearing regression; provider fixtures only."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from browser_config import browser_options
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox'])
 for base in [root,root/'android/app/build/generated/offlineAssets/workspace/home']:
  html=(base/'index.html').read_text();p=b.new_page();p.set_content('<html></html>')
  p.add_script_tag(path=str(root/'assets/explore-batch.js'));p.add_script_tag(path=str(root/'assets/navigation.js'))
  p.add_script_tag(content=html[html.index('window.WebPlaceCache='):html.index('let amapSearchCooldownUntil=')])
  result=p.evaluate('''()=>{const f=(state,coord)=>({properties:{name:'Jalan Kuching',state,country:'Malaysia'},geometry:{coordinates:coord}}), kl=f('Kuala Lumpur',[101.68,3.16]),sw=f('Sarawak',[110.5,1.2]);const ranked=searchRank([sw,kl],'Jalan Kuching, KL','explore',[110.5,1.2]);let key=WebPlaceCache.key('KLCC','tips','explore',[101.7,3.1]);WebPlaceCache.put(key,[kl]);let cached=WebPlaceCache.get(key);WebPlaceCache.clear();return {qualified:ranked[0].properties.state,distantStrong:nearbyOrQualifiedSearch([sw],'Jalan Kuching','explore',[101.68,3.16]),wrongStrong:strongSearchResult([sw],'Jalan Kuching, KL','explore'),ambiguous:ambiguousSearch([kl,sw],'Jalan Kuching','explore'),qualifiedAmbiguous:ambiguousSearch([kl,sw],'Jalan Kuching, KL','explore'),category:searchCategory(kl),literalStreet:searchRegion('Jalan Johor').name,cache:cached.length,cleared:WebPlaceCache.get(key)===null,deadband:NavAssist.stableCameraBearing(179,-179),turn:NavAssist.stableCameraBearing(0,170)};}''')
  assert result=={'qualified':'Kuala Lumpur','distantStrong':False,'wrongStrong':False,'ambiguous':True,'qualifiedAmbiguous':False,'category':'Street','literalStreet':'jalan johor','cache':1,'cleared':True,'deadband':179,'turn':28},result
  print('PASS',base,'explicit locality, ambiguity, categories, cache and bounded heading');p.close()
 b.close()
