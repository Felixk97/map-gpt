"""Staged Android map-first home with real Chromium/MapLibre and synthetic cached responses."""
from pathlib import Path
from urllib.parse import urlsplit
import json,mimetypes,sys
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'tests'))
from browser_config import browser_options
home=root/'android/app/build/generated/offlineAssets/workspace/home'
base='https://jalantuju.netlify.app/'
features=[]
for i in range(28):
 angle=3.07+i*.005
 features.append(dict(type='Feature',properties={'color':f'#{(7+i*7)%255:02x}{(13+i*11)%255:02x}{(63+i*17)%255:02x}'},geometry=dict(type='LineString',coordinates=[[101.61,angle],[101.77,angle+.004]])))
style={'version':8,'sources':{'cached-fixture':{'type':'geojson','data':{'type':'FeatureCollection','features':features}}},'layers':[{'id':'background','type':'background','paint':{'background-color':'#d4e4f6'}},{'id':'fixture','type':'line','source':'cached-fixture','paint':{'line-color':['get','color'],'line-width':6}}]}
with sync_playwright() as pw:
 b=pw.chromium.launch(**browser_options(),headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 def setup(cold=False,cached=True,reconnect_fixture=False,dpr=1,battery=False,defer_style=False,native=False,touch=False):
    ctx=b.new_context(viewport={'width':390,'height':844},device_scale_factor=dpr,service_workers='block',has_touch=touch,is_mobile=touch,**({'user_agent':'Android MaraudersMapAndroid/190'} if native else {}));page=ctx.new_page();page.set_default_timeout(11000);errors=[];mainnav=[];route_calls=[];style_requests=0
    page.style_attempts=[]
    page.rescue_attempts=[]
    page.pending_style=[]
    page.permission_requests=[]
    def classify(request):
       url=urlsplit(request.url)
       if url.hostname=='tiles.openfreemap.org' and url.path=='/styles/liberty':page.style_attempts.append(request.url)
       if url.hostname=='tile.openstreetmap.org' and url.path.endswith('.png'):page.rescue_attempts.append(request.url)
    page.on('request',classify)
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('framenavigated',lambda frame:mainnav.append(frame.url) if frame==page.main_frame else None)
    def serve(r):
       nonlocal style_requests
       u=urlsplit(r.request.url)
       if u.hostname=='jalantuju.netlify.app':
          if native and u.path=='/__android_location_permission':
             from urllib.parse import parse_qs
             page.permission_requests.append(int(parse_qs(u.query)['request'][0]))
             r.fulfill(status=204,body='');return
          if u.path in ('/.netlify/functions/route','/.netlify/functions/routing','/.netlify/functions/rail'):route_calls.append(u.path)
          local=home/(u.path.lstrip('/') or 'index.html')
          if local.is_file():
             mime='application/javascript' if local.suffix in ('.mjs','.js') else mimetypes.guess_type(local.name)[0] or 'application/octet-stream'
             r.fulfill(status=200,content_type=mime,body=local.read_bytes());return
       if u.hostname=='tiles.openfreemap.org' and u.path=='/styles/liberty':
          style_requests+=1
          if defer_style:page.pending_style.append(r);return
          if cached or (reconnect_fixture and style_requests>1):
             r.fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(style));return
       r.fulfill(status=404,body='')
    ctx.route('**/*',serve)
    page.add_init_script(f"""Object.defineProperty(navigator,'onLine',{{configurable:true,value:{'false' if cold else 'true'}}});window.gpsWatch=[];window.gpsStopped=[];window.gpsOneShots=[];Object.defineProperty(navigator,'geolocation',{{value:{{getCurrentPosition(ok,err){{gpsOneShots.push([ok,err]);}},watchPosition(ok,err){{gpsWatch.push([ok,err]);return gpsWatch.length}},clearWatch(id){{gpsStopped.push(id)}}}}}});window.giveFix=(index,lon,accuracy=7)=>gpsWatch[index][0]({{timestamp:Date.now(),coords:{{longitude:lon,latitude:3.1,accuracy,speed:0,heading:0}}}});""")
    if battery:page.add_init_script("if(location.origin==='https://jalantuju.netlify.app')localStorage.setItem('marauder.preferences.v40', JSON.stringify({battery:true}))")
    page.goto(base,wait_until='domcontentloaded');page.wait_for_function('!!window.AndroidMapHome')
    page.evaluate('AndroidMapHome.connection('+('false' if cold else 'true')+')')
    return ctx,page,errors,mainnav,route_calls
 # A native keyboard close is not a DOM click: retire its autocomplete explicitly.
 ime_ctx,ime_page,ime_errors,_,ime_calls=setup(touch=True,native=True)
 ime_page.wait_for_function('mapReady===true')
 ime_page.evaluate("""()=>{
   window.imeJobs=[];
   searchPlaces=(q,{signal,onLocal})=>new Promise(resolve=>{
     const rows=[{geometry:{coordinates:[101.7,3.1]},properties:{name:q}}];
     onLocal(rows);
     imeJobs.push({signal,complete:()=>resolve(rows)});
   });
 }""")
 ime_page.locator('#to').focus()
 ime_page.evaluate('AndroidMapHome.keyboard(true)')
 ime_page.locator('#to').fill('Fixture old address')
 ime_page.wait_for_function("imeJobs.length===1&&$('to').getAttribute('aria-expanded')==='true'")
 ime_page.evaluate('AndroidMapHome.keyboard(false)')
 assert ime_page.evaluate("document.activeElement!==$('to')&&$('to').getAttribute('aria-expanded')==='false'&&imeJobs[0].signal.aborted")
 ime_page.evaluate('async()=>{imeJobs[0].complete();await Promise.resolve();}')
 assert ime_page.evaluate("$('to').getAttribute('aria-expanded')==='false'&&!$('toSuggestions').classList.contains('show')")
 ime_page.locator('#to').focus()
 ime_page.evaluate('AndroidMapHome.keyboard(true)')
 ime_page.locator('#to').fill('Fixture new address')
 ime_page.wait_for_function('imeJobs.length===2')
 ime_page.evaluate('imeJobs[1].complete()')
 ime_page.get_by_role('option',name='Fixture new address',exact=False).wait_for()
 assert not ime_errors and not ime_calls,(ime_errors,ime_calls)
 ime_ctx.close()
 print('PASS: native keyboard dismissal clears outdated suggestions; typing again works',flush=True)
 if '--ime-close-only' in sys.argv:
    sys.exit(0)
 # Android cycling and motorcycle GPS startup failures must leave a usable route.
 mobility_ctx,mobility_page,mobility_errors,_,mobility_requests=setup(touch=True)
 mobility_page.wait_for_function('mapReady===true')
 for mode in ('cycle','motorcycle'):
    mobility_page.evaluate("""mode=>{
      setMode('drive');selectRoadProfile(mode);
      const pts=[[101.7,3.1],[101.702,3.1],[101.706,3.1]];
      window.fixtureGuide=MobilityGuideUI.mount($('routeResults'),{mode,from:'A',to:'B',points:pts,steps:[],minutes:8,provider:'fixture',target:pts.at(-1),distance:.7},
        {request:(pos,signal)=>new Promise(resolve=>fixtureJobs.push({signal,complete:()=>resolve(fixtureGuide.getRoute())})),draw(){fixtureDraws++;}});window.fixtureRoute=fixtureGuide.getRoute();window.fixtureJobs=[];window.fixtureDraws=0;
      window.gpsAttempt='throw';window.gpsCleared=[];
      navigator.geolocation.clearWatch=id=>gpsCleared.push(id);
      navigator.geolocation.watchPosition=(ok,err)=>{
        window.fixtureFix=ok;window.fixtureFailure=err;
        if(gpsAttempt==='throw')throw Error('Synthetic provider fail');
        if(gpsAttempt==='deny'){err({code:1});return 23;}
        return 42;
      };
      window.mobButtons=()=>[...$('routeResults').querySelectorAll('.mobility-guide button')];
      mobButtons()[0].click();
    }""",mode)
    assert mobility_page.evaluate('!mobButtons()[0].disabled&&mobButtons()[1].disabled&&!SmartHooks.active()'),(mode,mobility_errors)
    mobility_page.evaluate("gpsAttempt='deny';mobButtons()[0].click();fixtureFix(null)")
    assert mobility_page.evaluate('gpsCleared.join(",")==="23"&&!mobButtons()[0].disabled&&!SmartHooks.active()')
    mobility_page.evaluate("gpsAttempt='live';mobButtons()[0].click();fixtureFix(null);fixtureFailure({code:3})")
    assert mobility_page.evaluate('gpsCleared.join(",")==="23"&&mobButtons()[0].disabled&&SmartHooks.active()')
    # Mode tabs stay reachable on Android during cycle/motorcycle guidance.
    route_epoch=mobility_page.evaluate('routeEpoch')
    rail_tab=mobility_page.locator('.tab[data-tab="rail"]')
    rail_tab.click()
    assert mobility_page.evaluate('SmartHooks.active()&&activeMode==="drive"&&fixtureGuide.getRoute()===fixtureRoute&&gpsCleared.join(",")==="23"'), (mode,mobility_errors)
    assert mobility_page.evaluate('routeEpoch')==route_epoch
    assert rail_tab.get_attribute('aria-pressed')=='false'
    assert 'Stop active guidance' in mobility_page.locator('#status').text_content()
    mobility_page.evaluate("""()=>{
      const time=Date.now();Date.now=()=>time+3000;
      for(const dt of [0,2500])fixtureFix({coords:{longitude:101.7002,latitude:3.1,accuracy:7},timestamp:time+dt});
    }""")
    assert mobility_page.get_by_text('Matched to route',exact=False).is_visible()
    mobility_page.evaluate('mobButtons()[2].click()')
    assert mobility_page.evaluate('fixtureJobs.length===1')
    mobility_page.evaluate('''()=>{
      window.rewoundForMobility=Date.now()-3600000;Date.now=()=>rewoundForMobility;
      window.mobilityFresh=()=>fixtureFix({coords:{longitude:101.7002,latitude:3.1,accuracy:7},timestamp:Date.now()});
      mobilityFresh();
    }''')
    assert not mobility_page.get_by_text('Matched to route',exact=False).is_visible()
    assert mobility_page.evaluate('fixtureJobs[0].signal.aborted')
    mobility_page.evaluate('async()=>{fixtureJobs[0].complete();await Promise.resolve();}')
    assert mobility_page.evaluate('fixtureDraws===0&&gpsCleared.join(",")==="23"&&SmartHooks.active()&&fixtureGuide.getRoute()===fixtureRoute')
    mobility_page.evaluate('rewoundForMobility+=1500;mobilityFresh()')
    assert mobility_page.get_by_text('Matched to route',exact=False).is_visible()
    mobility_page.evaluate('mobButtons()[2].click()')
    assert mobility_page.evaluate('fixtureJobs.length===2&&!fixtureJobs[1].signal.aborted')
    mobility_page.evaluate('mobButtons()[1].click();fixtureJobs[1].complete();fixtureFix(null)')
    assert mobility_page.evaluate('fixtureJobs[1].signal.aborted&&fixtureDraws===0&&gpsCleared.join(",")==="23,42"&&!SmartHooks.active()&&fixtureGuide.getRoute()===fixtureRoute')
    rail_tab.click()
    assert mobility_page.evaluate('activeMode==="rail"')
    assert rail_tab.get_attribute('aria-pressed')=='true'
 assert not mobility_errors and not mobility_requests,(mobility_errors,mobility_requests)
 mobility_ctx.close()
 print('PASS: cycling and motorcycle retry GPS registration without dropping the route',flush=True)
 if '--mobility-start-only' in sys.argv:
    sys.exit(0)
 # Editing a route cancels old address lookups rather than spending on their fallbacks.
 geo_ctx,geo_page,geo_errors,_,geo_routes=setup(touch=True)
 geo_page.wait_for_function('mapReady===true')
 geo_page.evaluate("""()=>{
   const originalFetch=window.fetch,originalAmap=amapSearch;
   window.addressLookups=[];window.geoFallbacks=[];
   window.fetch=(url,opts)=>{const hit=new URL(url,location.href);
     if(hit.hostname!=='photon.komoot.io'||!hit.searchParams.get('q')?.startsWith('Fixture Cancel'))return originalFetch(url,opts);
     return new Promise(resolve=>{
       const f={aborted:false,finish:()=>resolve({ok:true,json:async()=>({features:[]})})};addressLookups.push(f);
       opts?.signal?.addEventListener('abort',()=>{f.aborted=true;f.finish();},{once:true});
     });
   };
   amapSearch=(q,kind,...args)=>{if(q.startsWith('Fixture Cancel')){
     if(kind==='geocode')geoFallbacks.push(q);
     return Promise.resolve([]);
   }return originalAmap(q,kind,...args);};
   window.tryOldRoute=mode=>{
     setMode(mode==='rail'?'rail':'drive');$('from').value='3.1, 101.7';$('to').value='Fixture Cancel '+mode;
     const start={drive:calculateDrivingRoute,rail:()=>$('railRouteBtn').onclick(),walk:()=>standaloneWalk(),
       wheelchair:()=>standaloneWalk(null,null,'wheelchair'),cycle:()=>mobilityRoute('cycle'),motorcycle:()=>mobilityRoute('motorcycle')};
     window.oldRouteDone=start[mode]();
   };
 }""")
 for case,mode in enumerate(('drive','rail','walk','wheelchair','cycle','motorcycle')):
    geo_page.evaluate('mode=>tryOldRoute(mode)',mode)
    geo_page.wait_for_function('n=>addressLookups.length===n',arg=case+1)
    geo_page.evaluate("""()=>{$('to').value='';$('to').dispatchEvent(new Event('input',{bubbles:true}));}""")
    was_aborted=geo_page.evaluate('n=>addressLookups[n].aborted',case)
    geo_page.evaluate('async n=>{addressLookups[n].finish();await oldRouteDone;}',case)
    assert was_aborted and geo_page.evaluate('geoFallbacks.length===0'), (mode,was_aborted,geo_page.evaluate('geoFallbacks'))
 assert not geo_errors and not geo_routes,(geo_errors,geo_routes)
 geo_ctx.close()
 print('PASS: editing six route profiles cancels pending address lookups and skips obsolete fallback',flush=True)
 if '--address-cancel-only' in sys.argv:
    sys.exit(0)
 # Re-entering identical text is a new edit, not consent to apply the old stop result.
 stop_ctx,stop_page,stop_errors,_,stop_routes=setup(touch=True)
 stop_page.wait_for_function('mapReady===true')
 stop_page.evaluate('''()=>{
    setMode('drive');
    window.stopJobs=[];
    searchPlaces=(q,{signal,kind})=>{
      if(kind!=='place')return Promise.resolve([]);
      return new Promise(resolve=>{
        const index=stopJobs.length;
        stopJobs.push({signal,finish:()=>resolve([{geometry:{coordinates:[101.7+index*.01,3.1]},properties:{name:index?'Updated fixture stop':'Outdated fixture stop'}}])});
      });
    };
    window.stopText=(text)=>{$('to').value=text;$('to').dispatchEvent(new Event('input',{bubbles:true}));};
    window.stopFixture=()=>$('appendDestination').onclick();
    stopText('Fixture Park');window.firstStop=stopFixture();
 }''')
 stop_page.wait_for_function('stopJobs.length===1')
 stop_page.evaluate("stopText('Different Place');stopText('Fixture Park')")
 first_aborted=stop_page.evaluate('stopJobs[0].signal?.aborted===true')
 if not first_aborted:
    stop_page.evaluate('async()=>{stopJobs[0].finish();await firstStop;}')
    assert stop_page.evaluate("JourneyToolsUI.stopCount()===0&&$('to').value==='Fixture Park'"), 'obsolete result inserted an old stop and cleared the revised destination'
 assert first_aborted and stop_page.evaluate("!$('appendDestination').disabled"), 'obsolete lookup was not cancelled and unlocked'
 stop_page.evaluate('()=>{window.secondStop=stopFixture();}')
 stop_page.wait_for_function('stopJobs.length===2')
 stop_page.evaluate('async()=>{stopJobs[0].finish();await firstStop;}')
 assert stop_page.evaluate("JourneyToolsUI.stopCount()===0&&$('to').value==='Fixture Park'&&$('appendDestination').disabled")
 stop_page.evaluate('async()=>{stopJobs[1].finish();await secondStop;}')
 assert stop_page.evaluate("JourneyToolsUI.stopCount()===1&&$('jtStops').textContent.includes('Updated fixture stop')&&$('to').value===''&&!$('appendDestination').disabled")
 assert not stop_errors and not stop_routes,(stop_errors,stop_routes)
 stop_ctx.close()
 print('PASS: editing and re-entering the same destination cancels an outdated stop lookup without touching the new one',flush=True)
 if '--stale-stop-only' in sys.argv:
    sys.exit(0)
 # Do not leak older keep-awake requests or duplicate one on tab visibility.
 wake_ctx,wake_page,wake_errors,_,wake_calls=setup(touch=True)
 wake_page.wait_for_function('mapReady===true')
 wake_page.evaluate("""()=>{
    Object.defineProperty(navigator,'wakeLock',{configurable:true,value:{request(){return new Promise(resolve=>{
      const state={releases:0};const lock=new EventTarget();
      lock.release=async()=>{state.releases++;lock.dispatchEvent(new Event('release'));};
      wakeFixtures.push({state,resolve:()=>resolve(lock)});
    });}}});
    window.wakeFixtures=[];
    setMode('rail');
    const a=[101.7,3.1],b=[101.71,3.11],leg={kind:'rail',route:'Synthetic train',from:'Fixture North',to:'Fixture South',operator:'Fixture',direction:'Fixture South',stops:['Fixture North','Fixture South'],stopCoords:[a,b]};
    TransitGuide.attach({legs:[leg],destinationName:'Fixture South'},$('railRouteResults'),()=>{throw Error('Unexpected replan');});
    $('railRouteResults').querySelector('.transit-guide-start').click();
    $('tgAwake').click();$('tgAwake').click();$('tgAwake').click();
 }""")
 assert wake_page.evaluate('wakeFixtures.length===2')
 wake_page.evaluate('wakeFixtures[1].resolve();wakeFixtures[0].resolve()')
 wake_page.wait_for_function('wakeFixtures[0].state.releases===1',timeout=2500)
 assert wake_page.evaluate("wakeFixtures[1].state.releases===0&&$('tgAwake').getAttribute('aria-pressed')==='true'")
 wake_page.evaluate("$('tgAwake').click();$('tgAwake').click();document.dispatchEvent(new Event('visibilitychange'));document.dispatchEvent(new Event('visibilitychange'))")
 assert wake_page.evaluate('wakeFixtures.length===3&&wakeFixtures[1].state.releases===1')
 wake_page.evaluate("$('tgStop').click();wakeFixtures[2].resolve()")
 wake_page.wait_for_function('wakeFixtures.every(f=>f.state.releases===1)')
 assert not wake_errors and not wake_calls,(wake_errors,wake_calls)
 wake_ctx.close()
 print('PASS: transit keep-awake releases obsolete requests and never duplicates pending work',flush=True)
 if '--transit-wake-only' in sys.argv:
    sys.exit(0)
 # Out-of-order weak transit samples must not erase the latest accepted fix.
 rail_ctx,rail_page,rail_errors,_,rail_calls=setup(touch=True)
 rail_page.wait_for_function('mapReady===true')
 rail_page.evaluate("""()=>{
    setMode('rail');
    const a=[101.7,3.1],b=[101.71,3.11],leg={kind:'rail',route:'Synthetic train',from:'Fixture North',to:'Fixture South',operator:'Fixture',direction:'Fixture South',stops:['Fixture North','Fixture South'],stopCoords:[a,b]};
    TransitGuide.attach({legs:[leg],destinationName:'Fixture South'},$('railRouteResults'),()=>{throw Error('Unexpected replan');});
    $('railRouteResults').querySelector('.transit-guide-start').click();$('tgNext').click();
    window.transitClock=Date.now();Date.now=()=>transitClock;
    window.transitFix=(accuracy,delta=0)=>gpsWatch[0][0]({timestamp:transitClock+delta,coords:{longitude:b[0],latitude:b[1],accuracy,speed:0,heading:0}});
    transitFix(7);
 }""")
 status=rail_page.locator('#tgLocation')
 strong=status.inner_text()
 assert 'GPS ±7 m' in strong,strong
 rail_page.evaluate('transitFix(90,-1000);transitFix(90)')
 assert status.inner_text()==strong,status.inner_text()
 rail_page.evaluate('transitClock+=1200;transitFix(90)')
 assert 'no proximity reminder' in status.inner_text()
 rail_page.evaluate('transitClock+=1200;transitFix(8)')
 assert 'GPS ±8 m' in status.inner_text()
 assert rail_page.evaluate("gpsWatch.length===1&&gpsStopped.length===0&&$('tgGPS').getAttribute('aria-pressed')==='true'")
 assert not rail_errors and not rail_calls,(rail_errors,rail_calls)
 rail_ctx.close()
 print('PASS: late weak transit readings do not clear a newer good GPS fix',flush=True)
 if '--transit-order-only' in sys.argv:
    sys.exit(0)
 # A newer weak GPS fix must cancel a pending reroute, never a duplicate fix.
 gps_ctx,gps_page,gps_errors,_,gps_calls=setup(touch=True)
 gps_page.wait_for_function('mapReady===true')
 gps_page.evaluate("""()=>{
    setMode('drive');
    const c=[[101.7,3.1],[101.7,3.105],[101.702,3.105]],old={provider:'Mapbox',duration:180,distance:800,geometry:{coordinates:c},legs:[{steps:[{name:'Original road',maneuver:{location:c[1],type:'turn',modifier:'right'},intersections:[]}]}]};
    window.weakOld=old;driveRoutes=[old];fromCoord=c[0];toCoord=c[2];
    window.weakClock=Date.now();Date.now=()=>weakClock;
    window.weakFix=(lon,lat,accuracy=7,dt=4000)=>{weakClock+=dt;gpsWatch[0][0]({timestamp:weakClock,coords:{longitude:lon,latitude:lat,accuracy,speed:0,heading:0}});};
    window.weakRequests=[];window.requestNavigationReroute=(point,signal,isCurrent)=>{
       const replacement={...old,geometry:{coordinates:[point,[101.701,3.104],c[2]]}};
       return new Promise((resolve,reject)=>weakRequests.push({signal,finish:()=>{if(isCurrent(replacement)){driveRoutes=[replacement];resolve(replacement);}else reject(Error('No longer current'));}}));
    };
    MarauderLanes.select(old);MarauderLanes.start();
    weakFix(101.7009,3.101);weakFix(101.7009,3.101);weakFix(101.7009,3.101);
 }""")
 gps_page.wait_for_function('weakRequests.length===1')
 gps_page.evaluate('weakFix(101.7009,3.101,90,0)')
 assert gps_page.evaluate('!weakRequests[0].signal.aborted'), 'duplicate bad fix canceled a newer request'
 gps_page.evaluate('weakFix(101.7009,3.101,90)')
 assert gps_page.evaluate("weakRequests[0].signal.aborted&&$('laneHint').textContent.includes('accuracy or freshness')&&driveRoutes[0]===weakOld&&gpsStopped.length===0"),gps_page.evaluate("({aborted:weakRequests[0].signal.aborted,hint:$('laneHint').textContent})")
 gps_page.evaluate('weakFix(101.7,3.101)')
 assert 'Waiting for a consistent position' in gps_page.locator('#laneHint').inner_text()
 gps_page.evaluate('weakFix(101.7,3.1011);weakRequests[0].finish()')
 gps_page.wait_for_timeout(100)
 assert gps_page.evaluate("driveRoutes[0]===weakOld&&$('laneHint').textContent.includes('GPS guidance')&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()")
 gps_page.evaluate('weakClock+=50000;weakFix(101.7009,3.102);weakFix(101.7009,3.102);weakFix(101.7009,3.102);weakFix(101.7009,3.102)')
 gps_page.wait_for_function('weakRequests.length===2')
 gps_page.evaluate('weakRequests[1].finish()')
 gps_page.wait_for_function('driveRoutes[0]!==weakOld&&gpsWatch.length===1&&gpsStopped.length===0')
 assert not gps_errors and not gps_calls,(gps_errors,gps_calls)
 gps_ctx.close()
 print('PASS: weak GPS cancels obsolete driving reroutes and recovers without restarting guidance',flush=True)
 if '--weak-gps-only' in sys.argv:
    sys.exit(0)
 # Use the staged touch build with injected voice lists; no real speech/provider calls.
 for scenario,language,voices,expected in [
  ('mixed','en',[{'lang':'en-GB','name':'Remote female','localService':False},{'lang':'en-GB','name':'Installed UK','localService':True}],'Installed UK'),
  ('wrong-language','en',[{'lang':'en-GB','name':'Remote EN','localService':False},{'lang':'ms-MY','name':'Installed Malay','localService':True}],None),
  ('no-voices','en',[],None),
  ('malay','ms',[{'lang':'ms-MY','name':'Remote Malay female','localService':False},{'lang':'ms_MY','name':'Installed Malay','localService':True}],'Installed Malay'),
  ('mandarin','zh',[{'lang':'zh-CN','name':'Remote Mandarin female','localService':False},{'lang':'zh-TW','name':'Installed Mandarin','localService':True}],'Installed Mandarin'),
  ('mixed-malay','ms',[{'lang':'ms-MY','name':'Installed Malay','localService':True}],'Installed Malay'),
  ('mixed-mandarin','zh',[{'lang':'zh-CN','name':'Installed Mandarin','localService':True}],'Installed Mandarin'),
 ]:
    voice_ctx,voice_page,voice_errors,_,voice_calls=setup(touch=True)
    if scenario=='wrong-language':
       voice_page.set_viewport_size({'width':320,'height':710})
    voice_page.wait_for_function('mapReady===true',timeout=18000)
    voice_page.evaluate("""([language,voices,scenario])=>{
       window.fixtureVoiceCalls=[];window.speechFixtures=voices;
       Object.defineProperties(speechSynthesis,{getVoices:{value:()=>window.speechFixtures},speak:{value:u=>fixtureVoiceCalls.push({name:u.voice?.name??null,volume:u.volume,lang:u.lang,text:u.text})}});
       window.SpeechSynthesisUtterance=function(t){this.text=t};
       setMode('drive');$('navLanguage').value=language;$('navLanguage').dispatchEvent(new Event('change'));
       const coords=[[101.7,3.1000],[101.7,3.1006],[101.7008,3.1006]];
       const route={provider:'Mapbox',duration:75,distance:160,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]};
       if (scenario==='mixed-malay'||scenario==='mixed-mandarin') route.legs[0].steps.push({maneuver:{location:coords[2],type:'provider-specific instruction'},intersections:[]});
       driveRoutes=[route];toCoord=coords.at(-1);
       window.voiceClock=Date.now();Date.now=()=>voiceClock;
       MarauderLanes.select(route);$('laneOpen').click();$('laneGps').click();
       for (const latitude of [3.1000,3.1001,3.1002]){window.voiceClock+=1500;gpsWatch[0][0]({timestamp:voiceClock,coords:{longitude:101.7,latitude,accuracy:7,speed:5,heading:0}});}
    }""",[language,voices,scenario])
    prompts=voice_page.evaluate('fixtureVoiceCalls')
    assert voice_page.evaluate("gpsWatch.length===1 && SmartHooks.active() && $('laneGps').textContent==='Stop guidance'"), scenario
    assert not voice_errors and not voice_calls,(scenario,voice_errors,voice_calls)
    if expected:
       assert prompts and all(x['name']==expected and x['volume']==.8 for x in prompts),(scenario,prompts)
       assert prompts[-1]['lang']=={'en':'en-GB','ms':'ms-MY','zh':'zh-CN'}[language],(scenario,prompts)
       assert voice_page.locator('#laneVoice').get_attribute('title') in ('',None),scenario
       if scenario in ('mixed-malay','mixed-mandarin'):
          assert all(('Belok kanan' if language=='ms' else '右转') in x['text'] and 'provider-specific' not in x['text'].lower() for x in prompts),(scenario,prompts)
    else:
       assert prompts==[],(scenario,prompts)
       button=voice_page.locator('#laneVoice')
       more=voice_page.locator('#navDetails')
       assert button.is_hidden() and more.get_attribute('aria-expanded')=='false',scenario
       more.click()
       assert button.is_visible() and more.get_attribute('aria-expanded')=='true',scenario
       assert voice_page.locator('#laneReroute').is_visible(),scenario
       assert button.inner_text()=='No local voice',scenario
       assert button.get_attribute('aria-pressed')=='true',scenario
       assert 'on-device voice' in button.get_attribute('title'),scenario
       assert 'Follow' in voice_page.locator('#laneHint').inner_text() or 'Obey' in voice_page.locator('#laneHint').inner_text(),scenario
       assert voice_page.evaluate("""(()=>{const row=$('laneVoice').parentElement,r=row.getBoundingClientRect();return [...row.children].every(el=>{const b=el.getBoundingClientRect();return b.width>0&&b.height>=40&&b.left>=r.left-1&&b.right<=r.right+1;});})()"""),scenario
       if scenario=='wrong-language':
          voice_page.evaluate("""()=>{window.speechFixtures=[{lang:'en-GB',name:'Newly installed voice',localService:true}];window.voiceClock+=1500;gpsWatch[0][0]({timestamp:voiceClock,coords:{longitude:101.7,latitude:3.10025,accuracy:7,speed:5,heading:0}});}""")
          assert button.inner_text()=='Voice on'
          assert button.get_attribute('title')==''
          assert voice_page.evaluate("fixtureVoiceCalls.length && fixtureVoiceCalls.every(x=>x.name==='Newly installed voice')")
       button.click()
       assert button.inner_text()=='Voice off'
       assert button.get_attribute('aria-pressed')=='false'
       assert button.get_attribute('title')==''
       more.click()
       assert button.is_hidden() and more.get_attribute('aria-expanded')=='false',scenario
    voice_ctx.close()
 print('PASS: staged Android driving prompts only use matching on-device voices',flush=True)
 if '--voice-only' in sys.argv:
    sys.exit(0)
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function("mapReady===true",timeout=18000)
 # RC172: measure actual rendered geometry at phone size, not merely CSS strings.
 layout=page.evaluate("""()=>{const rect=id=>document.getElementById(id).getBoundingClientRect();const app=document.querySelector('.app').getBoundingClientRect();const m=document.querySelector('.map-wrap').getBoundingClientRect();const s=document.querySelector('.sidebar').getBoundingClientRect();const buttons=['locate','zoomIn','zoomOut','toggle3d','onlineTerrain','mapReliefFeedback'].map(rect);return {map:m.height/app.height,sheet:s.height/app.height,buttonY:buttons.map(r=>r.top),buttonRight:buttons.map(r=>r.right),weather:rect('weatherPill').top,top:m.top};}""")
 assert .66<=layout['map']<=.74 and .26<=layout['sheet']<=.34,layout
 assert max(layout['buttonY'])-min(layout['buttonY'])<=2 and max(layout['buttonRight'])<=390,layout
 assert layout['weather']>=layout['top']+4,layout
 page.locator('#sheetSize').evaluate('(el)=>el.click()')
 page.wait_for_function("document.querySelector('.app').classList.contains('details-expanded')")
 assert page.locator('.sidebar').bounding_box()['height']>844*.60
 page.locator('#sheetSize').evaluate('(el)=>el.click()')
 # Simulate the usable viewport shrinking when the native keyboard opens.
 page.locator('#to').focus()
 page.set_viewport_size({'width':390,'height':410})
 page.wait_for_function("document.querySelector('.app').classList.contains('android-search-focus')")
 page.wait_for_function("(()=>{const r=$('to').getBoundingClientRect();return r.top>=0&&r.bottom<=410&&r.height>0})()")
 page.locator('#to').evaluate('(el)=>el.blur()')
 page.set_viewport_size({'width':390,'height':844})
 page.wait_for_function("!document.querySelector('.app').classList.contains('android-search-focus')")
 # Real route result presentation automatically opens the sheet and scrolls to the cards.
 page.evaluate("""()=>{setMode('drive');$('routeResults').innerHTML='<div style="height:700px">Fixture alternatives</div>';showResults($('routeResults'));}""")
 page.wait_for_function("document.querySelector('.app').classList.contains('details-expanded')")
 page.wait_for_function("(()=>{const r=$('routeResults').getBoundingClientRect(),p=document.querySelector('.sidebar').getBoundingClientRect();return r.top>=p.top&&r.top<p.bottom})()")
 # Manual collapse is honored when a later provider result arrives for the same request.
 page.locator('#sheetSize').evaluate('(el)=>el.click()')
 page.evaluate("showResults($('routeResults'))")
 page.wait_for_timeout(120)
 assert not page.evaluate("document.querySelector('.app').classList.contains('details-expanded')")
 # A genuinely new request may expand again, and scrolling within it prevents re-jumps.
 page.evaluate("routeEpoch++;showResults($('routeResults'))")
 page.wait_for_function("document.querySelector('.app').classList.contains('details-expanded')")
 page.evaluate("document.querySelector('.sidebar').dispatchEvent(new WheelEvent('wheel',{deltaY:100}));document.querySelector('.sidebar').scrollTop=0;showResults($('routeResults'))")
 page.wait_for_timeout(120)
 assert page.evaluate("document.querySelector('.sidebar').scrollTop===0")
 page.locator('#sheetSize').evaluate('(el)=>el.click()')
 page.evaluate("setMode('explore')")
 assert page.locator('#offlineMainMap').is_hidden()
 assert page.locator('#settingsOffline').is_hidden()
 assert page.locator('button[aria-label="Saved routes"]').is_hidden()
 # Use the real web navigation entry with a synthetic driving route. No routing service is called.
 page.evaluate("""()=>{const c=[[101.7,3.1],[101.7,3.105],[101.702,3.105]];const route={provider:'Mapbox',duration:120,distance:800,geometry:{coordinates:c},legs:[{steps:[{name:'Jalan fixture',maneuver:{location:c[1],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];window.MarauderLanes.select(route);window.MarauderLanes.start();window.mapBefore=map;}""")
 page.wait_for_function('gpsWatch.length===1 && SmartHooks.active()')
 page.evaluate('giveFix(0,101.7)')
 page.evaluate('AndroidMapHome.connection(false)')
 assert page.locator('#androidConnection').is_visible()
 assert page.evaluate('mapReady===true&&map===mapBefore&&SmartHooks.active()&&gpsStopped.length===0')
 page.locator('#routeBtn').evaluate('(el)=>el.click()')
 assert 'reconnect to calculate' in page.locator('#androidConnection').inner_text()
 assert calls==[]
 # Exercise non-click route entry points before they can clear the cached route or stop GPS.
 page.evaluate("""async()=>{await Promise.resolve();$('from').value='Fixture start';$('to').value='Fixture destination';window.oldRouteEpoch=routeEpoch;window.knownDest=toCoord;$('driveAt').dispatchEvent(new Event('change'));await calculateDrivingRoute();await standaloneWalk();await mobilityRoute('cycle');await $('railRouteBtn').onclick();replanTransitHere([101.73,3.13]);const leg={kind:'walk',routeGeometry:[[101.7,3.1],[101.71,3.1]],walkSteps:[{point:[101.71,3.1],instruction:'Continue'}]};await verifyWalks({legs:[leg]},null,{});window.verifiedPathRetained=!!leg.routeGeometry;}""")
 assert page.evaluate("routeEpoch===oldRouteEpoch&&toCoord===knownDest&&verifiedPathRetained&&$('from').value==='Fixture start'&&SmartHooks.active()&&gpsWatch.length===1&&gpsStopped.length===0"),page.evaluate("({routeEpoch,oldRouteEpoch,from:$('from').value,active:SmartHooks.active(),watches:gpsWatch.length,stops:gpsStopped.length})")
 assert calls==[]
 page.evaluate('AndroidMapHome.connection(true)')
 assert page.locator('#androidConnection').is_hidden()
 assert len(nav)==1 and page.evaluate('map===mapBefore&&SmartHooks.active()&&gpsWatch.length===1')
 ctx.close()
 # Android has automatic offline GPS only. Offline search must not send users into hidden downloads.
 ctx,page,errors,nav,calls=setup(cold=True,native=True)
 page.wait_for_function('mapReady===true')
 page.locator('#to').press_sequentially('ZZZ fixture unavailable place QQQ')
 miss=page.locator('#toSuggestions [role=status]')
 miss.wait_for()
 page.wait_for_function("document.querySelector('#toSuggestions [role=status]')?.textContent.startsWith('No nearby saved matches')")
 assert 'Reconnect to search for more places' in miss.inner_text(), miss.inner_text()
 assert page.locator('#offlineDownload').is_hidden() and page.locator('#toSuggestions [role=option]').count()==0
 assert len(nav)==1 and calls==[] and not errors,errors
 ctx.close()
 # The offline status must not paint over the weather pill on cached mobile maps.
 for width,height in [(320,568),(390,844)]:
    ctx,page,errors,nav,calls=setup()
    page.set_viewport_size({'width':width,'height':height})
    page.wait_for_function('mapReady===true')
    page.evaluate("window.preBannerMap=map;AndroidMapHome.connection(false)")
    page.locator('#androidConnection').wait_for()
    rects=page.evaluate("""()=>{const r=id=>document.getElementById(id).getBoundingClientRect();const b=r('androidConnection'),w=r('weatherPill'),first=r('locate');return {bannerBottom:b.bottom,weatherTop:w.top,locateTop:first.top};}""")
    assert rects['bannerBottom']<=rects['weatherTop'],rects
    page.locator('#weatherPill').click()
    assert page.locator('#weatherPill').get_attribute('aria-expanded')=='true'
    page.locator('#weatherClose').click()
    page.locator('#zoomIn').click()
    # Opening search still uses the keyboard-resized viewport, then restores the notice spacing.
    page.locator('#to').focus()
    page.set_viewport_size({'width':width,'height':300})
    page.wait_for_function("document.querySelector('.app').classList.contains('android-search-focus')")
    page.wait_for_function("(()=>{const r=$('to').getBoundingClientRect();return r.top>=0&&r.bottom<=300&&r.height>0})()")
    page.locator('#to').evaluate('(el)=>el.blur()')
    page.set_viewport_size({'width':width,'height':height})
    page.wait_for_function("!document.querySelector('.app').classList.contains('android-search-focus')")
    page.locator('#locate').click()
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate('giveFix(0,101.705)')
    page.wait_for_function('!!window.__androidGpsMarker')
    page.evaluate("AndroidMapHome.connection(true)")
    page.locator('#androidConnection').wait_for(state='hidden')
    page.wait_for_function("Math.abs(document.querySelector('.app').getBoundingClientRect().top)<1")
    assert page.evaluate('map===preBannerMap&&mapReady&&gpsWatch.length===1&&gpsStopped.length===1')
    assert len(nav)==1 and calls==[] and not errors,errors
    ctx.close()
 # A mapped-walk response outstanding when internet is lost must not replace a selected scheduled route.
 ctx,page,errors,nav,calls=setup(native=True)
 page.set_viewport_size({'width':390,'height':844})
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('rail');$('from').value='3.123623, 101.727809';$('to').value='3.113, 101.663';window.pendingWalks=[];const old=JourneyRuntime.request;JourneyRuntime.request=(url,opts)=>{if(!url.endsWith('/routing'))return old(url,opts);const q=JSON.parse(opts.body);if(q.mode!=='walk')return old(url,opts);return new Promise(resolve=>pendingWalks.push({signal:opts.signal,done:()=>resolve(new Response(JSON.stringify({coordinates:[q.from,q.to],distance:.2,minutes:5,walkProfile:q.walkProfile,provider:'Fixture route'})))}));};requestTransit=(from,to)=>{const j=RailBackup.alternatives(from,to,{exclude:['SA']})[0],now=Math.floor(Date.now()/1000)+8*3600;Object.assign(j,{option:'rail',depart:now,arrive:now+2100,minutes:35,waitingMinutes:4});j.legs.forEach((l,i)=>Object.assign(l,{departure:now+i*300,arrival:now+(i+1)*300,operator:'Fixture rail'}));window.selectedFixtureJourney=j;return Promise.resolve({options:[j],feeds:['Fixture feed']});};}""")
 page.locator('#railRouteBtn').click()
 page.wait_for_function("pendingWalks.length>0&&!!$('railRouteResults').querySelector('.transit-choice')")
 page.evaluate("window.initialWalks=pendingWalks.slice();window.beforePaths=selectedFixtureJourney.legs.filter(l=>l.routeGeometry).length;AndroidMapHome.connection(false);AndroidMapHome.connection(true);initialWalks.forEach(x=>x.done());")
 page.wait_for_timeout(350)
 assert page.evaluate("selectedFixtureJourney.legs.filter(l=>l.routeGeometry).length===beforePaths&&initialWalks.every(x=>x.signal.aborted&&x.signal.reason==='connection-lost')"),page.evaluate("({beforePaths,after:selectedFixtureJourney.legs.filter(l=>l.routeGeometry).length,aborted:initialWalks.map(x=>x.signal.aborted)})")
 assert page.locator('#railRouteResults .transit-choice').count()==1
 page.get_by_role('button',name='Refresh walking paths',exact=True).click()
 page.wait_for_function('pendingWalks.length>initialWalks.length')
 page.evaluate('pendingWalks.slice(initialWalks.length).forEach(x=>x.done())')
 page.wait_for_function("selectedFixtureJourney.legs.filter(l=>l.routeGeometry).length>beforePaths")
 assert page.locator('#railRouteResults .transit-choice').count()==1
 # Checking a new path must leave the previously mapped directions intact while waiting.
 page.evaluate("window.lastGood=selectedFixtureJourney.legs.filter(l=>l.routeGeometry).map(l=>[l,l.routeGeometry]);window.manualStart=pendingWalks.length")
 page.get_by_role('button',name='Refresh walking paths',exact=True).click()
 page.wait_for_function('pendingWalks.length>manualStart')
 assert page.evaluate('lastGood.length>0&&lastGood.every(([l,path])=>l.routeGeometry===path)'),page.evaluate('({stored:lastGood.length,visible:selectedFixtureJourney.legs.filter(l=>l.routeGeometry).length})')
 page.evaluate("window.interruptedManual=pendingWalks.slice(manualStart);AndroidMapHome.connection(false);AndroidMapHome.connection(true);interruptedManual.forEach(x=>x.done())")
 page.wait_for_function("!Array.from($('railRouteResults').querySelectorAll('button')).find(b=>b.textContent==='Refresh walking paths').disabled")
 assert page.evaluate("lastGood.every(([l,path])=>l.routeGeometry===path)&&interruptedManual.every(x=>x.signal.aborted)")
 page.evaluate('window.finalStart=pendingWalks.length')
 page.get_by_role('button',name='Refresh walking paths',exact=True).click()
 page.wait_for_function('pendingWalks.length>finalStart')
 page.evaluate('pendingWalks.slice(finalStart).forEach(x=>x.done())')
 page.wait_for_function('lastGood.every(([l,path])=>Array.isArray(l.routeGeometry)&&l.routeGeometry!==path)')
 assert len(nav)==1 and calls==[] and not errors,errors
 ctx.close()
 # Explicit Locate while reading a different area must reuse a still-fresh offline fix.
 ctx,page,errors,nav,calls=setup(cold=True,native=True)
 page.wait_for_function('mapReady===true')
 def approve_locate(number):
    page.locator('#locate').click()
    from time import monotonic
    deadline=monotonic()+4
    while len(page.permission_requests)<number and monotonic()<deadline:page.wait_for_timeout(30)
    assert len(page.permission_requests)==number
    page.evaluate(f'AndroidMapHome.locationPermissionResult({page.permission_requests[-1]},true)')
 approve_locate(1)
 page.wait_for_function('gpsWatch.length===1')
 page.evaluate("()=>{window.locateClock=Date.now();Date.now=()=>locateClock;giveFix(0,101.705);}")
 page.wait_for_function("Math.abs(map.getCenter().lng-101.705)<1e-6")
 page.evaluate("window.initialPin=window.__androidGpsMarker;map.jumpTo({center:[101.735,3.13]})")
 approve_locate(2)
 page.wait_for_timeout(400)
 assert page.evaluate("Math.abs(map.getCenter().lng-101.705)<1e-6&&window.__androidGpsMarker===initialPin&&gpsWatch.length===1"),page.evaluate("({center:map.getCenter().lng,watch:gpsWatch.length,requests:gpsOneShots.length})")
 assert "GPS location found" in page.locator("#androidLocationNotice").inner_text()
 # A genuinely weak fix cannot be used for re-centering even when a stale pin is visible.
 page.evaluate("locateClock+=1200;giveFix(0,101.706,80);map.jumpTo({center:[101.737,3.135]})")
 approve_locate(3)
 page.wait_for_timeout(400)
 assert page.evaluate("Math.abs(map.getCenter().lng-101.737)<1e-6&&initialPin.getElement().classList.contains('android-gps-stale')")
 page.evaluate('locateClock+=1200;giveFix(0,101.7052);locateClock+=1200;giveFix(0,101.7053)')
 page.wait_for_function("Math.abs(map.getCenter().lng-101.7053)<1e-6")
 assert page.evaluate('window.__androidGpsMarker===initialPin&&gpsWatch.length===1&&gpsStopped.length===0&&gpsOneShots.length===0')
 assert len(nav)==1 and calls==[] and not errors,errors
 ctx.close()
 # A silent GPS gap must require confirmed recovery even if delayed sensor callbacks still carry usable timestamps.
 for timer_fired in (True,False):
    ctx,page,errors,nav,calls=setup(cold=True)
    page.wait_for_function('mapReady===true')
    page.locator('#locate').click()
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate("""()=>{window.sensorNow=Date.now();Date.now=()=>sensorNow;window.sendSensor=(lon,age)=>gpsWatch[0][0]({timestamp:sensorNow-age,coords:{longitude:lon,latitude:3.1,accuracy:7}});sendSensor(101.705,0);window.gpsPin=window.__androidGpsMarker;}""")
    page.wait_for_function('!!gpsPin')
    if timer_fired:
       page.evaluate('sensorNow+=16001')
       page.wait_for_function('gpsPin.getElement().classList.contains("android-gps-stale")')
       page.evaluate('sendSensor(101.7055,8000)')
    else:
       page.evaluate('sensorNow+=16001;sendSensor(101.7055,8000)')
    assert page.evaluate("window.__androidGpsMarker===gpsPin&&gpsPin.getElement().classList.contains('android-gps-stale')&&Math.abs(gpsPin.getLngLat().lng-101.705)<1e-7"),page.evaluate("({pin:gpsPin.getLngLat().lng,notice:$('status').textContent})")
    page.wait_for_timeout(1100)
    page.evaluate('sensorNow+=1200;sendSensor(101.7056,8000)')
    assert page.evaluate("window.__androidGpsMarker===gpsPin&&!gpsPin.getElement().classList.contains('android-gps-stale')&&Math.abs(gpsPin.getLngLat().lng-101.7056)<1e-7&&gpsWatch.length===1")
    assert len(nav)==1 and calls==[] and not errors,errors
    ctx.close()
 # Opening weather on a cached offline map with no prior forecast must not leave a permanent loading state.
 ctx,page,errors,nav,calls=setup(cold=True)
 page.set_viewport_size({'width':320,'height':568})
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{window.weatherFixtureCalls=0;const fetchOriginal=window.fetch;window.fetch=(url,options)=>{if(typeof url!=='string'||!url.startsWith('https://api.open-meteo.com/'))return fetchOriginal(url,options);weatherFixtureCalls++;const time='2026-12-09T12:00';return Promise.resolve(new Response(JSON.stringify({elevation:35,current:{time,temperature_2m:30,apparent_temperature:32,weather_code:80},hourly:{time:[time],temperature_2m:[30],precipitation_probability:[70],weather_code:[80]}})));};}""")
 page.locator('#weatherPill').click()
 panel=page.locator('#weatherContent')
 assert 'Reconnect to check local weather' in panel.inner_text(),panel.inner_text()
 page.locator('#weatherRefresh').click()
 assert page.evaluate('weatherFixtureCalls===0') and 'Reconnect to check local weather' in panel.inner_text()
 page.evaluate('AndroidMapHome.connection(true)')
 page.wait_for_function("weatherFixtureCalls===1&&!!$('weatherContent').querySelector('.weather-cards')")
 page.evaluate('AndroidMapHome.connection(false)')
 assert panel.locator('.weather-cards').is_visible() and page.evaluate('weatherFixtureCalls===1')
 page.locator('#weatherClose').click()
 assert page.evaluate('mapReady') and len(nav)==1 and calls==[] and not errors,errors
 ctx.close()
 # Verify pointer-origin user scroll plus touch selection, not automatic scroll-into-view.
 ctx,page,errors,nav,calls=setup(native=True,touch=True)
 page.set_viewport_size({'width':320,'height':568})
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';document.querySelector('input[name=tollMode][value=normal]').checked=true;window.syntheticRoutes=0;driveRequest=async(o,d)=>{syntheticRoutes++;return Array.from({length:5},(_,i)=>{const bend=[101.703+i*.001,3.105];return {provider:'Fixture',tollStatus:'unknown',distance:1500+i*500,duration:200+i*75,geometry:{type:'LineString',coordinates:[o,bend,d]},legs:[{steps:[{name:'Fixture road',maneuver:{location:bend,type:'turn',modifier:'right'},intersections:[]}]}]};});};}""")
 page.locator('#routeBtn').click()
 page.wait_for_function("driveRoutes.length===5&&document.querySelector('.app').classList.contains('details-expanded')")
 page.wait_for_function("(()=>{const out=$('routeResults').getBoundingClientRect(),p=document.querySelector('.sidebar').getBoundingClientRect();return out.top>p.top&&out.top<p.bottom})()")
 def scroll_panel():
    page.mouse.move(150,520)
    page.mouse.wheel(0,250)
    page.wait_for_timeout(190)
 before=page.evaluate("document.querySelector('.sidebar').scrollTop")
 def first_visible():
    return page.evaluate("""(()=>{const r=document.querySelector('[data-route-index="4"]');const b=r.getBoundingClientRect(),y=b.top+b.height/2,x=b.left+b.width/2;return y>230&&y<555&&r.contains(document.elementFromPoint(x,y))?[x,y]:null})()""")
 visible=first_visible()
 for _ in range(7):
    if visible:break
    scroll_panel()
    visible=first_visible()
 assert page.evaluate("document.querySelector('.sidebar').scrollTop")>before
 assert visible, { 'before': before,'after':page.evaluate("document.querySelector('.sidebar').scrollTop")}
 page.touchscreen.tap(*visible)
 assert page.locator('[data-route-index="4"]').get_attribute('aria-pressed')=='true'
 assert page.evaluate("syntheticRoutes===1&&gpsWatch.length===0") and len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
 ctx.close()
 # Actual passenger guidance must honor step-free station access rather than recommend closer stairs.
 for profile in ('wheelchair','normal','unknown'):
    ctx,page,errors,nav,calls=setup(native=True,touch=True)
    page.wait_for_function('mapReady===true')
    page.evaluate("""profile=>{setMode('rail');const access=(name,point,accessible)=>({name,coord:point,accessible});const a=[101.7,3.1],b=[101.71,3.11],lift=profile!=='unknown';const leg={kind:'rail',route:'Synthetic train',from:'Fixture North',to:'Fixture South',operator:'Fixture',direction:'Fixture South',stops:['Fixture North','Fixture South'],stopCoords:[a,b],boardingPlatform:'a2',boardingAccess:[access('Stair entrance',[101.7001,3.1],false),access('Lift entrance',[101.7008,3.1],lift)],alightingAccess:[access('Stair exit',[101.7101,3.11],false),access('Lift exit',[101.7108,3.11],lift)]};const j={legs:[leg],destinationName:'Fixture South',walkProfile:profile==='normal'?'normal':'wheelchair'};TransitGuide.attach(j,$('railRouteResults'),()=>{throw Error('Unexpected replan');},p=>{window.requestedAccess=p;});}""",profile)
    page.get_by_role('button',name='Start journey & GPS reminders',exact=True).tap()
    page.wait_for_function("SmartHooks.active()&&gpsWatch.length===1&&$('transitGuide').dataset.phase==='board'")
    access_text=page.locator('#tgAccessText').inner_text()
    expected={'wheelchair':'Lift entrance','normal':'Stair entrance','unknown':'not confirmed'}[profile]
    assert expected in access_text,(profile,access_text)
    page.locator('#tgAccessMap').tap()
    assert page.evaluate("profile=>profile==='unknown'?requestedAccess.fallback===true:requestedAccess.accessible===(profile==='wheelchair')",profile)
    assert page.locator('#tgPlatformValue').inner_text()=='A2'
    page.locator('#tgNext').tap()
    page.wait_for_function("$('transitGuide').dataset.phase==='ride'")
    access_text=page.locator('#tgAccessText').inner_text()
    expected={'wheelchair':'Lift exit','normal':'Stair exit','unknown':'not confirmed'}[profile]
    assert expected in access_text,(profile,access_text)
    page.locator('#tgAccessMap').tap()
    assert page.evaluate("profile=>profile==='unknown'?requestedAccess.fallback===true:requestedAccess.accessible===(profile==='wheelchair')",profile)
    assert 'not published' in page.locator('#tgPlatformLabel').inner_text() and not page.locator('#tgPlatformValue').inner_text().strip()
    assert len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
    ctx.close()
 # The online Locate pin must relinquish ownership to the offline watcher.
 ctx,page,errors,nav,calls=setup(native=True)
 page.set_viewport_size({'width':1024,'height':844})
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';document.querySelector('input[name=tollMode][value=normal]').checked=true;window.fixtureRouteChecks=0;driveRequest=async(o,d)=>{fixtureRouteChecks++;const points=[o,[101.705,3.106],d];return [{provider:'Fixture',distance:1450,duration:250,geometry:{type:'LineString',coordinates:points},legs:[{steps:[]}]}];};}""")
 page.locator('#routeBtn').click()
 page.wait_for_function("driveRoutes.length===1&&!!$('routeResults').querySelector('[data-route-index]')")
 page.evaluate("window.routeBeforeLocate=driveRoutes[0];window.originBeforeLocate=fromCoord;")
 page.locator('#locate').click()
 from time import monotonic
 stop_at=monotonic()+5
 while not page.permission_requests and monotonic()<stop_at:page.wait_for_timeout(40)
 assert len(page.permission_requests)==1
 page.evaluate(f'AndroidMapHome.locationPermissionResult({page.permission_requests[0]},true)')
 page.wait_for_function('gpsOneShots.length===1')
 page.evaluate("gpsOneShots[0][0]({timestamp:Date.now(),coords:{latitude:3.1,longitude:101.705,accuracy:7}})")
 page.wait_for_function('!!androidLocateMarker')
 assert page.evaluate('driveRoutes[0]===routeBeforeLocate&&fromCoord===originBeforeLocate')
 page.evaluate("window.previousLocate=androidLocateMarker;window.mapBeforeHandoff=map;window.originBeforeHandoff=fromCoord;AndroidMapHome.connection(false)")
 page.wait_for_function('gpsWatch.length===1')
 page.evaluate('giveFix(0,101.712)')
 page.wait_for_function('!!window.__androidGpsMarker')
 assert page.evaluate("!previousLocate.getElement().isConnected&&window.__androidGpsMarker.getElement().isConnected&&map===mapBeforeHandoff&&fromCoord===originBeforeHandoff"),page.evaluate("({old:previousLocate.getElement().isConnected,newPin:window.__androidGpsMarker.getElement().isConnected})")
 page.evaluate('AndroidMapHome.connection(true)')
 assert page.evaluate("map===mapBeforeHandoff&&mapReady&&!previousLocate.getElement().isConnected&&window.__androidGpsMarker===null&&gpsWatch.length===1&&gpsStopped.length===1&&driveRoutes[0]===routeBeforeLocate&&fromCoord===originBeforeLocate&&fixtureRouteChecks===1")
 assert len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
 ctx.close()
 # A route preview must not block Locate or Expand map on mobile.
 for width,height in ((320,568),(390,844),(740,360),(568,320)):
    ctx,page,errors,nav,calls=setup(native=True)
    page.set_viewport_size({'width':width,'height':height})
    page.wait_for_function('mapReady===true')
    page.evaluate("""()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';document.querySelector('input[name=tollMode][value=normal]').checked=true;window.fixtureRouteChecks=0;driveRequest=async(o,d)=>{fixtureRouteChecks++;const points=[o,[101.705,3.106],d];return [{provider:'Fixture',distance:1450,duration:250,geometry:{type:'LineString',coordinates:points},legs:[{steps:[]}]}];};}""")
    page.locator('#routeBtn').click()
    page.wait_for_function("driveRoutes.length===1&&!!$('routeResults').querySelector('[data-route-index]')")
    page.evaluate("window.routeBeforeLocate=driveRoutes[0];window.originBeforeLocate=fromCoord;")
    clickable=page.evaluate("""()=>Object.fromEntries(['locate','laneOpen','weatherPill','mapViewBtn'].map(id=>{const e=$(id),r=e.getBoundingClientRect(),top=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [id,e.contains(top)?id:top?.id||top?.tagName];}))""")
    assert all(key==value for key,value in clickable.items()),clickable
    if width>height:
       assert page.locator('.map-wrap').bounding_box()['height']>=186
       assert page.locator('.sidebar').bounding_box()['height']>=120
       page.locator('[data-route-index="0"]').click()
       assert page.locator('[data-route-index="0"]').get_attribute('aria-pressed')=='true'
    page.locator('#mapViewBtn').click()
    page.wait_for_function("document.querySelector('.app').classList.contains('map-expanded')")
    page.locator('#locate').click()
    page.wait_for_function("$('locate').disabled")
    page.evaluate("mapAvailability('failed')")
    assert page.locator('#mapRescue').is_visible() or page.locator('#mapRescueFromLoading').is_visible()
    assert len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
    ctx.close()
 # Repeated taps on the same pending drive search should not repeat provider work.
 ctx,page,errors,nav,calls=setup(native=True,touch=True)
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';document.querySelector('input[name=tollMode][value=normal]').checked=true;window.pendingDriveFixtures=[];driveRequest=(o,d,avoid,signal)=>new Promise(resolve=>{const c=[o,[101.707,3.106],d];pendingDriveFixtures.push({target:d,avoid,signal,complete:()=>resolve([{provider:'Fixture',distance:1500,duration:250,geometry:{type:'LineString',coordinates:c},legs:[{steps:[]}]}])});});}""")
 page.locator('#routeBtn').tap()
 page.wait_for_function('pendingDriveFixtures.length===1')
 page.locator('#routeBtn').tap()
 page.wait_for_timeout(200)
 assert page.evaluate('pendingDriveFixtures.length===1&&!pendingDriveFixtures[0].signal.aborted'),page.evaluate("pendingDriveFixtures.map(x=>x.signal.aborted)")
 page.evaluate("document.querySelector('input[name=tollMode][value=avoid]').checked=true")
 page.locator('#routeBtn').tap()
 page.wait_for_function('pendingDriveFixtures.length===2&&pendingDriveFixtures[1].avoid')
 assert page.evaluate('pendingDriveFixtures[0].signal.aborted')
 page.locator('#to').fill('3.12, 101.72')
 page.locator('#routeBtn').tap()
 page.wait_for_function('pendingDriveFixtures.length===3')
 page.evaluate('pendingDriveFixtures.forEach(x=>x.complete())')
 page.wait_for_function('driveRoutes.length===1')
 assert page.evaluate('pendingDriveFixtures[1].signal.aborted&&Math.abs(driveRoutes[0].geometry.coordinates.at(-1)[0]-101.72)<1e-7')
 assert len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
 ctx.close()
 # A repeated rail search must not restart pending schedules or replace the visible backup.
 ctx,page,errors,nav,calls=setup(native=True,touch=True)
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('rail');$('from').value='3.123623, 101.727809';$('to').value='3.113, 101.663';window.pendingRailFixtures=[];requestTransit=(o,d,depart,signal)=>new Promise(resolve=>{const j=RailBackup.alternatives(o,d,{exclude:['SA']})[0],now=Math.floor(Date.now()/1000)+8*3600;Object.assign(j,{option:'rail',depart:now,arrive:now+2100,minutes:35,waitingMinutes:4});j.legs.forEach((l,i)=>Object.assign(l,{departure:now+i*300,arrival:now+(i+1)*300,operator:'Fixture rail'}));pendingRailFixtures.push({depart,signal,complete:()=>resolve({options:[j],feeds:['Fixture']})});});}""")
 page.locator('#railRouteBtn').tap()
 page.wait_for_function("pendingRailFixtures.length===1&&!!$('scheduleState')")
 page.evaluate("window.backupBeforeSecondTap=$('scheduleState')")
 page.locator('#railRouteBtn').tap()
 page.wait_for_timeout(250)
 assert page.evaluate("pendingRailFixtures.length===1&&!pendingRailFixtures[0].signal.aborted&&$('scheduleState')===backupBeforeSecondTap"),page.evaluate("({calls:pendingRailFixtures.length,aborted:pendingRailFixtures[0].signal.aborted,backupSame:$('scheduleState')===backupBeforeSecondTap})")
 page.evaluate("$('departAt').value='2026-12-11T18:00'")
 page.locator('#railRouteBtn').tap()
 page.wait_for_function("pendingRailFixtures.length===2&&pendingRailFixtures[1].depart==='2026-12-11T18:00'")
 page.evaluate('pendingRailFixtures.forEach(x=>x.complete())')
 page.wait_for_function("!!$('railRouteResults').querySelector('.transit-choice')")
 assert page.evaluate('pendingRailFixtures[0].signal.aborted&&!pendingRailFixtures[1].signal.aborted')
 assert len(nav)==1 and not errors,(nav,errors)
 ctx.close()
 # The map-first homepage must keep Expand map separately tappable from rescue even with no route.
 style['sources']['cached-fixture']['attribution']='Fixture map attribution'
 for width,height in ((320,568),(390,844),(740,360)):
    ctx,page,errors,nav,calls=setup(native=True,touch=True)
    page.set_viewport_size({'width':width,'height':height})
    page.wait_for_function('mapReady===true')
    assert not page.locator('#mapRescueOpen').is_visible()
    assert page.locator('#mapRecoverySettings').count()==1
    page.locator('.maplibregl-ctrl-attrib').wait_for(state='visible')
    controls=page.evaluate("""()=>Object.fromEntries(['mapViewBtn'].map(id=>{const e=$(id),r=e.getBoundingClientRect(),top=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return [id,e.contains(top)?id:top?.id||top?.tagName];}))""")
    assert all(k==v for k,v in controls.items()),controls
    page.locator('#mapViewBtn').tap()
    page.wait_for_function("document.querySelector('.app').classList.contains('map-expanded')")
    page.locator('#mapViewBtn').tap()
    page.wait_for_function("!document.querySelector('.app').classList.contains('map-expanded')")
    assert page.evaluate('mapReady&&gpsWatch.length===0') and len(nav)==1 and calls==[] and not errors,(nav,calls,errors)
    ctx.close()
 style['sources']['cached-fixture'].pop('attribution')
 # RC173 native permission handshake: simulated Activity response, not OS permission testing.
 ctx,page,errors,nav,calls=setup(native=True)
 page.wait_for_function('mapReady===true')
 page.locator('#locate').click()
 page.wait_for_function("$('locate').disabled")
 from time import monotonic
 deadline=monotonic()+10
 while not page.permission_requests and monotonic()<deadline:page.wait_for_timeout(50)
 assert len(page.permission_requests)==1
 token=page.permission_requests[0]
 page.evaluate(f'AndroidMapHome.locationPermissionResult({token-1},true)')
 assert page.locator('#locate').is_disabled() and page.evaluate('gpsOneShots.length===0')
 page.evaluate(f"AndroidMapHome.locationPermissionResult({token},false,'Fixture permission denied')")
 assert page.locator('#locate').is_enabled() and 'Fixture permission denied' in page.locator('#androidLocationNotice').inner_text()
 page.locator('#locate').click()
 deadline=monotonic()+10
 while len(page.permission_requests)<2 and monotonic()<deadline:page.wait_for_timeout(50)
 assert len(page.permission_requests)==2
 token=page.permission_requests[-1]
 page.evaluate(f'AndroidMapHome.locationPermissionResult({token},true)')
 page.wait_for_function('gpsOneShots.length===1')
 page.evaluate("gpsOneShots[0][0]({timestamp:Date.now(),coords:{longitude:101.71,latitude:3.1,accuracy:9}})")
 page.wait_for_function("$('from').value==='My location'")
 assert 'Location found' in page.locator('#androidLocationNotice').inner_text()
 page.locator('#locate').click()
 deadline=monotonic()+10
 while len(page.permission_requests)<3 and monotonic()<deadline:page.wait_for_timeout(50)
 assert len(page.permission_requests)==3
 token=page.permission_requests[-1]
 page.evaluate("setMode('drive');$('from').value='Different origin'")
 page.evaluate(f'AndroidMapHome.locationPermissionResult({token},true)')
 assert page.locator('#locate').is_enabled() and page.evaluate("gpsOneShots.length===1&&$('from').value==='Different origin'")
 assert len(nav)==1 and not errors,errors
 ctx.close()
 # RC177: weak one-shot GPS triggers one bounded watch; a precise fix stops it.
 ctx,page,errors,nav,calls=setup(native=True)
 page.wait_for_function('mapReady===true')
 page.locator('#locate').click()
 deadline=monotonic()+10
 while not page.permission_requests and monotonic()<deadline:page.wait_for_timeout(50)
 assert len(page.permission_requests)==1
 page.evaluate(f'AndroidMapHome.locationPermissionResult({page.permission_requests[0]},true)')
 page.wait_for_function('gpsOneShots.length===1')
 page.evaluate("gpsOneShots[0][0]({timestamp:Date.now(),coords:{longitude:101.71,latitude:3.1,accuracy:180}})")
 page.wait_for_function('gpsWatch.length===1')
 assert 'Improving GPS' in page.locator('#androidLocationNotice').inner_text()
 assert page.evaluate("$('from').value!=='My location'")
 page.evaluate('giveFix(0,101.712,9)')
 page.wait_for_function("$('from').value==='My location'&&gpsStopped.length===1")
 assert page.evaluate('gpsStopped[0]===1')
 page.locator('#locate').click()
 deadline=monotonic()+10
 while len(page.permission_requests)<2 and monotonic()<deadline:page.wait_for_timeout(50)
 assert len(page.permission_requests)==2
 page.evaluate(f'AndroidMapHome.locationPermissionResult({page.permission_requests[-1]},true)')
 page.wait_for_function('gpsOneShots.length===2')
 page.evaluate("gpsOneShots[1][1]({code:3,message:'Fixture timeout'})")
 page.wait_for_function('gpsWatch.length===2')
 page.evaluate("AndroidMapHome.pause();giveFix(1,101.78,7)")
 assert page.evaluate('gpsStopped.length===2&&gpsStopped[1]===2&&Math.abs(userPos[0]-101.712)<0.000001')
 assert len(nav)==1 and not errors,errors
 ctx.close()
 # Simulate active walking guidance with an available hidden-engine callback as a worst case.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate("""()=>{setMode('rail');window.transitLocalAttempts=0;window.transitReplacementRequests=0;const leg={kind:'walk',from:'Fixture start',to:'Fixture station',routeGeometry:[[101.7,3.1],[101.701,3.1],[101.702,3.1]],walkSteps:[{point:[101.701,3.1],instruction:'Turn left'}]};window.oldWalkShape=leg.routeGeometry;window.walkFixture=leg;TransitGuide.attach({walkingOnly:true,legs:[leg]},$('railRouteResults'),()=>{transitReplacementRequests++;},null,{refreshWalk:async()=>{transitReplacementRequests++;return {routeGeometry:oldWalkShape};},refreshWalkOffline:async()=>{transitLocalAttempts++;return {routeGeometry:oldWalkShape};}});}""")
 page.get_by_text('Start journey & GPS reminders',exact=True).evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1')
 page.evaluate('giveFix(0,101.7);AndroidMapHome.connection(false)')
 page.locator('#tgReplan').evaluate('(el)=>el.click()')
 page.locator('#tgWalkReplan').evaluate('(el)=>el.click()')
 assert page.evaluate("transitLocalAttempts===0&&transitReplacementRequests===0&&walkFixture.routeGeometry===oldWalkShape&&SmartHooks.active()&&gpsStopped.length===0")
 assert 'No internet' in page.locator('#tgWalkUpdate').inner_text()
 assert calls==[] and not errors,errors
 page.evaluate('AndroidMapHome.connection(true);giveFix(0,101.7)')
 page.locator('#tgReplan').evaluate('(el)=>el.click()')
 page.wait_for_function('transitReplacementRequests===1')
 assert page.evaluate('SmartHooks.active()&&gpsStopped.length===0')
 ctx.close()
 # These fixtures deliberately deliver a slow result even after the supplied signal is aborted.
 import os
 case=os.environ.get('MAP_RACE_CASE','')
 if case in ('','walk'):
    ctx,page,errors,nav,calls=setup()
    page.wait_for_function('mapReady===true')
    page.evaluate("""()=>{setMode('rail');const geometry=[[101.7,3.1],[101.701,3.1],[101.702,3.1]],leg={kind:'walk',from:'A',to:'B',routeGeometry:geometry,walkSteps:[{point:geometry[1],instruction:'Continue'}]};window.oldGeometry=geometry;window.walkLeg=leg;window.updated=0;TransitGuide.attach({walkingOnly:true,legs:[leg]},$('railRouteResults'),()=>{},null,{refreshWalk:async(p,signal)=>{window.walkSignal=signal;return new Promise(resolve=>window.completeWalk=()=>resolve({routeGeometry:[[101.7,3.1],[101.703,3.1]],walkSteps:[{point:[101.703,3.1],instruction:'Different direction'}]}));},onWalkUpdate(){updated++;}});}""")
    page.get_by_text('Start journey & GPS reminders',exact=True).evaluate('(el)=>el.click()')
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate("giveFix(0,101.7);$('tgReplan').click()")
    page.wait_for_function('typeof completeWalk==="function"')
    page.evaluate("AndroidMapHome.connection(false);AndroidMapHome.connection(true);completeWalk()")
    page.wait_for_timeout(100)
    assert page.evaluate("walkLeg.routeGeometry===oldGeometry&&updated===0&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()"),page.evaluate("({updated,aborted:walkSignal.aborted,gps:gpsWatch.length,stops:gpsStopped.length})")
    assert page.evaluate('walkSignal.aborted')
    # Reconnect permits a new explicit replan, without stopping the existing GPS watcher.
    page.evaluate("completeWalk=null;$('tgReplan').click()")
    page.wait_for_function('typeof completeWalk==="function"')
    page.evaluate('completeWalk()')
    page.wait_for_function('updated===1')
    assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===0') and not errors,errors
    ctx.close()
 if case in ('','cycle'):
    ctx,page,errors,nav,calls=setup()
    page.wait_for_function('mapReady===true')
    page.evaluate("""()=>{setMode('drive');selectRoadProfile('cycle');$('locate').click();window.draws=0;window.oldCycle={mode:'cycle',from:'A',to:'B',points:[[101.7,3.1],[101.701,3.1],[101.702,3.1]],steps:[],minutes:2,provider:'fixture',target:[101.702,3.1],distance:.2};window.replacementCycle={...oldCycle,points:[[101.7,3.1],[101.703,3.1],[101.702,3.1]]};window.cycle=MobilityGuideUI.mount($('routeResults'),oldCycle,{request:(p,signal)=>{window.cycleSignal=signal;return new Promise(resolve=>window.completeCycle=()=>resolve(replacementCycle));},draw(){draws++}});}""")
    page.locator('.mobility-guide').get_by_text('Start GPS guidance',exact=True).evaluate('(el)=>el.click()')
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate("giveFix(0,101.7002)")
    page.get_by_text('Replan from current GPS',exact=True).evaluate('(el)=>el.click()')
    page.wait_for_function('typeof completeCycle==="function"')
    page.evaluate('AndroidMapHome.connection(false);completeCycle()')
    page.wait_for_timeout(100)
    assert page.evaluate('draws===0&&cycle.getRoute().points[1][0]===101.701&&gpsWatch.length===1&&gpsStopped.length===0'),page.evaluate('({draws,aborted:cycleSignal.aborted,point:cycle.getRoute().points[1]})')
    assert page.evaluate('cycleSignal.aborted')
    page.evaluate("()=>{const realNow=Date.now;Date.now=()=>realNow()+6000;window.legacyAttempts=0;OfflineReplan.maps=async()=>{legacyAttempts++;return []};}")
    page.get_by_text('Replan from current GPS',exact=True).evaluate('(el)=>el.click()')
    assert page.evaluate('legacyAttempts===0&&SmartHooks.active()') and not errors,page.evaluate('({legacyAttempts,active:SmartHooks.active(),mobilityActive:MobilityGuideUI.active?.(),source:SmartHooks.active.toString(),watched:gpsWatch.length,stops:gpsStopped.length,online:navigator.onLine})')
    page.evaluate('AndroidMapHome.connection(true);giveFix(0,101.7002);completeCycle=null')
    page.get_by_text('Replan from current GPS',exact=True).evaluate('(el)=>el.click()')
    page.wait_for_function('typeof completeCycle==="function"')
    page.evaluate('completeCycle()')
    page.wait_for_function('draws===1')
    assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===0')
    ctx.close()
 if case in ('','road'):
    ctx,page,errors,nav,calls=setup()
    page.wait_for_function('mapReady===true')
    page.evaluate("""()=>{setMode('drive');const c=[[101.7,3.1],[101.7,3.105],[101.702,3.105]],old={provider:'Mapbox',duration:180,distance:800,geometry:{coordinates:c},legs:[{steps:[{name:'Original road',maneuver:{location:c[1],type:'turn',modifier:'right'},intersections:[]}]}]};window.oldRoad=old;driveRoutes=[old];fromCoord=c[0];toCoord=c[2];window.roadClock=Date.now();Date.now=()=>roadClock;window.roadFix=(lon,lat,dt=4000)=>{roadClock+=dt;gpsWatch[0][0]({timestamp:roadClock,coords:{longitude:lon,latitude:lat,accuracy:7,speed:0,heading:0}});};window.roadAttempts=0;window.roadCommits=0;window.requestNavigationReroute=(point,signal,isCurrent)=>{roadAttempts++;window.roadSignal=signal;const next={...old,geometry:{coordinates:[point,[101.701,3.104],c[2]]}};return new Promise((resolve,reject)=>window.completeRoad=()=>{if(!isCurrent(next))return reject(Error('Not current'));roadCommits++;driveRoutes=[next];resolve(next);});};MarauderLanes.select(old);MarauderLanes.start();}""")
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate('roadFix(101.7009,3.101);roadFix(101.7009,3.101);roadFix(101.7009,3.101)')
    page.wait_for_function('roadAttempts===1')
    page.evaluate("AndroidMapHome.connection(false); roadFix(101.7009,3.101); AndroidMapHome.connection(true); completeRoad()")
    page.wait_for_timeout(100)
    assert page.evaluate('roadSignal.aborted&&roadCommits===0&&driveRoutes[0]===oldRoad&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()'),page.evaluate('({commits:roadCommits,aborted:roadSignal.aborted,hint:$("laneHint").textContent})')
    # Another genuine online off-route sequence can still trigger a fresh accepted replacement.
    page.evaluate('roadClock+=50000;roadFix(101.7009,3.102);roadFix(101.7009,3.102);roadFix(101.7009,3.102);roadFix(101.7009,3.102)')
    page.wait_for_function('roadAttempts===2')
    page.evaluate('completeRoad()')
    page.wait_for_function('roadCommits===1')
    assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()') and not errors,errors
    ctx.close()

 # Use the actual Find driving route control and a delayed synthetic provider.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';document.querySelector('input[name=tollMode][value="normal"]').checked=true;const coords=[[101.7,3.1],[101.705,3.106],[101.71,3.11]];window.mockRequests=[];const saved=JourneyRuntime.request;JourneyRuntime.request=(url,opts)=>{if(!url.endsWith('/routing'))return saved(url,opts);return new Promise(resolve=>mockRequests.push({signal:opts.signal,complete:()=>resolve(new Response(JSON.stringify({routes:[{provider:'Mapbox',tollStatus:'unknown',distance:1450,duration:250,geometry:{type:'LineString',coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]}]}),{headers:{'content-type':'application/json'}}))}));};}''')
 page.locator('#routeBtn').evaluate('(el)=>el.click()')
 page.wait_for_function('mockRequests.length===1')
 page.evaluate('AndroidMapHome.connection(false);AndroidMapHome.connection(true);mockRequests[0].complete()')
 page.wait_for_timeout(350)
 assert page.evaluate("mockRequests[0].signal.aborted&&driveRoutes.length===0&&(!$('routeResults').textContent.includes('Comparing driving routes'))"),page.evaluate("({aborted:mockRequests[0].signal.aborted,routes:driveRoutes.length,status:$('status').textContent})")
 assert page.locator('#mapAvailability').is_hidden()
 assert page.evaluate("$('from').value==='3.1, 101.7'&&$('to').value==='3.11, 101.71'&&gpsWatch.length===0")
 # A later request can proceed normally. The completed route must survive another loss.
 page.locator('#routeBtn').evaluate('(el)=>el.click()')
 page.wait_for_function('mockRequests.length===2')
 page.evaluate('mockRequests[1].complete()')
 page.wait_for_function("driveRoutes.length===1&&!!map.getSource('route')")
 page.evaluate("window.completedRoad=driveRoutes[0];AndroidMapHome.connection(false)")
 assert page.evaluate("driveRoutes[0]===completedRoad&&!mockRequests[1].signal.aborted&&mapReady===true")
 # A time-field change must not discard a route while the GPS session is active.
 page.evaluate("AndroidMapHome.connection(true);MarauderLanes.start();$('driveAt').dispatchEvent(new Event('change'))")
 assert page.evaluate("driveRoutes[0]===completedRoad&&mockRequests.length===2&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()")
 page.evaluate("$('laneClose').click()")
 assert page.evaluate('gpsStopped.length===1&&!SmartHooks.active()')
 # Also cover loss during optional enrichment, after the route response already arrived.
 page.evaluate("()=>{AndroidMapHome.connection(true);window.enrichRelease=null;window.savedEnrich=enrichDriving;enrichDriving=async r=>{await new Promise(resolve=>window.enrichRelease=resolve);return savedEnrich(r)};}")
 page.locator('#routeBtn').evaluate('(el)=>el.click()')
 page.wait_for_function('mockRequests.length===3')
 page.evaluate('mockRequests[2].complete()')
 page.wait_for_function('enrichRelease!==null')
 assert page.evaluate('driveRoutes.length===0')
 page.evaluate('AndroidMapHome.connection(false);AndroidMapHome.connection(true);enrichRelease()')
 page.wait_for_timeout(200)
 assert page.evaluate("mockRequests[2].signal.aborted&&driveRoutes.length===0&&mapReady===true") and not errors,errors
 ctx.close()

 # The actual public transport search renders a bundled route before the scheduled provider answers.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('rail');$('from').value='3.123623, 101.727809';$('to').value='3.113, 101.663';window.scheduledAttempts=[];requestTransit=(from,to,depart,signal,progress)=>{progress('Fixture: checking schedules');const option=RailBackup.alternatives(from,to,{exclude:['SA']})[0];const now=Math.floor(Date.now()/1000)+8*3600;Object.assign(option,{option:'rail',depart:now,arrive:now+2100,minutes:35,waitingMinutes:4});option.legs.forEach((leg,i)=>Object.assign(leg,{departure:now+300*i,arrival:now+300*(i+1),minutes:5,operator:'Fixture rail'}));return new Promise(resolve=>scheduledAttempts.push({signal,complete:()=>resolve({options:[option],feeds:['Fixture feed']})}));};}''')
 page.locator('#railRouteBtn').evaluate('(el)=>el.click()')
 page.wait_for_function('scheduledAttempts.length===1&&!!map.getSource("rail-route")')
 assert 'timetable not verified' in page.locator('#railRouteResults').inner_text()
 page.evaluate('''()=>{const expected=RailBackup.alternatives([101.727809,3.123623],[101.663,3.113],{exclude:['SA']})[1];window.expectedRailRoad=RailBackup.signature(expected);const attach=TransitGuide.attach;TransitGuide.attach=(j,...args)=>{window.attachedRail=RailBackup.signature(j);return attach(j,...args);};[...$('railRouteResults').querySelectorAll('button')].find(b=>b.textContent.startsWith('Option 2')).click();}''')
 page.evaluate("window.bundledSummary=$('railRouteResults').querySelector('.card');AndroidMapHome.connection(false);AndroidMapHome.connection(true);scheduledAttempts[0].complete()")
 page.wait_for_timeout(250)
 assert page.evaluate("scheduledAttempts[0].signal.aborted&&bundledSummary.isConnected&&!$('railRouteResults').querySelector('.transit-choice')"),page.evaluate("({aborted:scheduledAttempts[0].signal.aborted,scheduled:!!$('railRouteResults').querySelector('.transit-choice'),status:$('status').textContent})")
 assert 'timetable' in page.locator('#scheduleState').inner_text()
 assert page.evaluate('attachedRail===expectedRailRoad')
 assert page.get_by_text('Save journey for offline reference',exact=True).is_hidden()
 assert page.get_by_text('Save to offline journey library',exact=True).is_hidden()
 page.evaluate('AndroidMapHome.connection(false)')
 page.locator('#railRouteResults').get_by_text('Start journey & GPS reminders',exact=True).evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate("giveFix(0,101.727809);AndroidMapHome.connection(true);$('retryRail').click()")
 assert page.evaluate('scheduledAttempts.length===1&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()')
 page.evaluate("$('tgStop').click()")
 assert page.evaluate('gpsStopped.length===1&&!SmartHooks.active()')
 # A later explicit retry while online still renders a genuine scheduled result and GPS can start.
 page.locator('#retryRail').evaluate('(el)=>el.click()')
 page.wait_for_function('scheduledAttempts.length===2')
 page.evaluate('scheduledAttempts[1].complete()')
 page.locator('.transit-choice').first.wait_for(state='attached')
 page.locator('#railRouteResults').get_by_text('Start journey & GPS reminders',exact=True).evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===2&&SmartHooks.active()')
 page.evaluate("AndroidMapHome.connection(false);AndroidMapHome.connection(true);$('railRouteBtn').click()")
 assert page.evaluate('scheduledAttempts.length===2&&gpsWatch.length===2&&gpsStopped.length===1&&SmartHooks.active()') and not errors,errors
 ctx.close()

 # Actual route profile and search buttons with slow synthetic provider replies.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');$('from').value='3.1, 101.7';$('to').value='3.11, 101.71';const coords=[[101.7,3.1],[101.705,3.106],[101.71,3.11]];window.profileRequests=[];const old=JourneyRuntime.request;JourneyRuntime.request=(url,opts)=>{if(!url.endsWith('/routing'))return old(url,opts);const input=JSON.parse(opts.body);if(!['walk','cycle','motorcycle'].includes(input.mode))return old(url,opts);return new Promise(resolve=>profileRequests.push({mode:input.mode,profile:input.walkProfile,signal:opts.signal,complete:()=>resolve(new Response(JSON.stringify({provider:'Fixture',mode:input.mode,walkProfile:input.walkProfile,distance:1.45,minutes:25,coordinates:coords,steps:[],walkSteps:[]}),{headers:{'content-type':'application/json'}}))}));};}''')
 import os
 test_profiles=[('walkRouteBtn','walk','normal'),('wheelRouteBtn','walk','wheelchair'),('cycleRouteBtn','cycle',None),('motorcycleRouteBtn','motorcycle',None)]
 fixture_profile=os.environ.get('MAP_FIXTURE_PROFILE')
 if fixture_profile:test_profiles=[row for row in test_profiles if row[0]==fixture_profile]
 for i,(button,mode,profile) in enumerate(test_profiles):
    begin=2*i
    guide='#routeResults .transit-guide-start' if mode=='walk' else '#routeResults .mobility-guide'
    page.locator('#'+button).evaluate('(el)=>el.click()')
    page.locator('#routeBtn').evaluate('(el)=>el.click()')
    page.wait_for_function('n=>profileRequests.length===n',arg=begin+1)
    assert page.evaluate('i=>profileRequests[i].mode',begin)==mode
    assert page.evaluate('i=>profileRequests[i].profile??null',begin)==profile
    page.evaluate('i=>{AndroidMapHome.connection(false);AndroidMapHome.connection(true);profileRequests[i].complete()}',begin)
    page.wait_for_timeout(100)
    assert page.evaluate('i=>profileRequests[i].signal.aborted',begin) and not page.locator(guide).count(),page.evaluate('i=>({aborted:profileRequests[i].signal.aborted,results:$("routeResults").textContent})',begin)
    assert 'Route search interrupted' in page.locator('#routeResults').inner_text()
    assert page.evaluate("$('from').value==='3.1, 101.7'&&$('to').value==='3.11, 101.71'&&gpsWatch.length===0")
    page.locator('#routeBtn').evaluate('(el)=>el.click()')
    page.wait_for_function('n=>profileRequests.length===n',arg=begin+2)
    page.evaluate('i=>profileRequests[i].complete()',begin+1)
    page.locator(guide).wait_for(state='attached')
    assert page.get_by_text('Keep route when offline',exact=True).is_hidden()
    page.evaluate('AndroidMapHome.connection(false);AndroidMapHome.connection(true)')
    assert not page.evaluate('i=>profileRequests[i].signal.aborted',begin+1) and page.locator(guide).count()==1
 if not fixture_profile:
    page.evaluate('''()=>{window.legacyWrites=0;OfflineNav.saveForHandoff=async()=>{legacyWrites++;throw Error('legacy hold');};const box=$('offlineAutoSave');box.checked=true;box.dispatchEvent(new Event('change'));}''')
    page.locator('#routeResults .mobility-guide').get_by_text('Start GPS guidance',exact=True).evaluate('(el)=>el.click()')
    page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
    page.evaluate("window.preActiveMode=roadProfile;window.activeMobility=$('routeResults').querySelector('.mobility-guide');$('walkRouteBtn').click();AndroidMapHome.connection(false);AndroidMapHome.connection(true)")
    assert page.evaluate('preActiveMode===roadProfile&&activeMobility.isConnected&&gpsWatch.length===1&&gpsStopped.length===0&&legacyWrites===0&&SmartHooks.active()')
 assert not errors,errors
 ctx.close()

 # Actual GPS/3D roads controls. A stationary fix must not re-upload an unchanged schematic ribbon.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');const coords=Array.from({length:35},(_,i)=>[101.7,3.1+i*.001]);const route={provider:'Mapbox',duration:500,distance:3500,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[14],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);window.perfClock=Date.now();Date.now=()=>perfClock;window.roadPerfFix=(lat,dt=1200)=>{perfClock+=dt;gpsWatch[0][0]({timestamp:perfClock,coords:{longitude:101.7,latitude:lat,accuracy:7,speed:0,heading:0}});};MarauderLanes.select(route);MarauderLanes.start();}''')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate('roadPerfFix(3.103);roadPerfFix(3.103)')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 page.wait_for_function("RoadView.enabled&&!!map.getSource('v22-road-fallback')")
 page.evaluate('''()=>{const ribbon=map.getSource('v22-road-fallback');const write=ribbon.setData.bind(ribbon);window.ribbonWrites=0;window.drawnRibbon=null;ribbon.setData=data=>{ribbonWrites++;drawnRibbon=data;return write(data);};for(let i=0;i<12;i++)roadPerfFix(3.103+(i%2)*.000006);}''')
 assert page.evaluate('ribbonWrites===0&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()'),page.evaluate('({ribbonWrites,hint:$("laneHint").textContent})')
 page.evaluate('roadPerfFix(3.1033,4000);roadPerfFix(3.1033,4000);roadPerfFix(3.1033)')
 assert page.evaluate('ribbonWrites===1&&drawnRibbon.features.length===1&&mapReady&&RoadView.enabled'),page.evaluate('({ribbonWrites,hint:$("laneHint").textContent})')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 assert page.evaluate('!RoadView.enabled&&ribbonWrites===2&&drawnRibbon.features.length===0&&gpsStopped.length===0')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 assert page.evaluate('RoadView.enabled&&ribbonWrites===3&&drawnRibbon.features.length===1&&gpsStopped.length===0')
 assert not errors,errors
 ctx.close()

 # Drive a known progress window on a dense route through the staged route/GPS controls.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');const coords=Array.from({length:10000},(_,i)=>[101.7,3.1+i*.00001]);const route={provider:'Mapbox',duration:1600,distance:11000,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[3000],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);window.matchClock=Date.now();Date.now=()=>matchClock;window.emitMatch=(lat,lon=101.7)=>{matchClock+=1100;gpsWatch[0][0]({timestamp:matchClock,coords:{longitude:lon,latitude:lat,accuracy:7,speed:6,heading:0}});};MarauderLanes.select(route);MarauderLanes.start();}''')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate('emitMatch(3.102);emitMatch(3.1021);emitMatch(3.1022)')
 page.wait_for_function("$('laneHint').textContent.includes('GPS guidance')")
 page.evaluate('''()=>{const locate=LaneGuide.locate;window.globalMatches=0;window.localMatches=0;window.localOffsetReads=0;LaneGuide.locate=function(p,idx,...bounds){if(!bounds.length){globalMatches++;return locate(p,idx);}localMatches++;const offsets=new Proxy(idx.offsets,{get(target,key,receiver){if(typeof key==='string'&&/^[0-9]+$/.test(key))localOffsetReads++;return Reflect.get(target,key,receiver);}});return locate(p,{...idx,offsets},...bounds);};for(let i=0;i<10;i++)emitMatch(3.1023+i*.0001);}''')
 assert page.evaluate('globalMatches===0&&localMatches===10&&localOffsetReads<5500&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()'),page.evaluate('({globalMatches,localMatches,localOffsetReads,hint:$("laneHint").textContent})')
 # An off-route fix still performs a full lookup as a fallback.
 page.evaluate('matchClock+=3000;emitMatch(3.1034,101.7009)')
 assert page.evaluate('globalMatches>=1&&gpsWatch.length===1&&gpsStopped.length===0')
 assert not errors,errors
 ctx.close()

 # Real 3D Roads control: offline context remains schematic; only missing detailed context retries.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');const coords=[[101.7,3.1],[101.7,3.104],[101.701,3.11]];const route={provider:'Mapbox',duration:180,distance:1000,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);window.detailCalls=[];window.detailBuilds=0;window.signInputs=[];const build=RoadGeometry.build;RoadGeometry.build=(...args)=>{detailBuilds++;return build(...args);};for(const key of ['mappedSigns','matchSignCandidates']){const matcher=RoadGeometry[key];if(matcher)RoadGeometry[key]=(rows,...args)=>{signInputs.push({key,rows,bytes:JSON.stringify(rows).length});return matcher(rows,...args);};}const original=window.fetch;window.fetch=(url,opts)=>{if(!String(url).startsWith('https://overpass-api.de/api/interpreter'))return original(url,opts);return new Promise(resolve=>detailCalls.push({signal:opts.signal,complete:()=>resolve(new Response(JSON.stringify({elements:[{type:'way',id:1,tags:{highway:'primary',lanes:'2',name:'Fixture road',oneway:'yes',destination:'Fixture northbound',description:'x'.repeat(5000)},geometry:Array.from({length:500},(_,i)=>({lat:3.1+i*.000045,lon:101.7}))}]}),{status:200}))}));};MarauderLanes.select(route);MarauderLanes.start();}''')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate('giveFix(0,101.7);AndroidMapHome.connection(false)')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 page.wait_for_function("RoadView.enabled&&!!map.getSource('v22-road-fallback')")
 assert page.evaluate('detailCalls.length===0&&gpsWatch.length===1&&gpsStopped.length===0'),page.evaluate('({attempts:detailCalls.length,status:$("roadViewStatus").textContent})')
 assert 'Offline' in page.locator('#roadViewStatus').inner_text()
 page.evaluate('AndroidMapHome.connection(true);dispatchEvent(new Event("online"))')
 page.wait_for_function('detailCalls.length===1')
 page.evaluate('AndroidMapHome.connection(false);detailCalls[0].complete()')
 page.wait_for_timeout(120)
 assert page.evaluate('detailCalls[0].signal.aborted&&detailBuilds===0&&RoadView.enabled&&SmartHooks.active()')
 page.evaluate('AndroidMapHome.connection(true)')
 page.wait_for_function('detailCalls.length===2')
 page.evaluate('detailCalls[1].complete()')
 page.wait_for_function("$('roadViewStatus').textContent.includes('Approximate OSM roads')")
 assert page.evaluate('detailBuilds===1&&gpsWatch.length===1&&gpsStopped.length===0')
 assert page.locator('#mappedSign').is_visible() and 'Fixture northbound' in page.locator('#mappedSign').inner_text()
 assert page.evaluate("signInputs.length===1&&signInputs[0].key==='matchSignCandidates'&&signInputs[0].bytes<250"),page.evaluate('signInputs.map(x=>({key:x.key,bytes:x.bytes}))')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 page.locator('#navRoadView').evaluate('(el)=>el.click()')
 page.wait_for_function('signInputs.length===2')
 assert page.evaluate('detailCalls.length===2&&detailBuilds===1&&signInputs[0].rows===signInputs[1].rows')
 assert page.locator('#mappedSign').is_visible() and 'Fixture northbound' in page.locator('#mappedSign').inner_text()
 page.evaluate('AndroidMapHome.connection(false);AndroidMapHome.connection(true);dispatchEvent(new Event("online"))')
 page.wait_for_timeout(450)
 assert page.evaluate('detailCalls.length===2&&RoadView.enabled&&SmartHooks.active()') and not errors,errors
 ctx.close()

 # The Android recovery UI must not show raw renderer or provider messages.
 ctx,page,errors,nav,calls=setup(cold=True,cached=False)
 page.wait_for_function('typeof map!=="undefined" && !!map')
 page.locator('#mapRescueFromLoading').evaluate('(el)=>el.click()')
 page.locator('#mapRescue').wait_for(state='visible')
 page.locator('#mapRescue summary').click()
 page.evaluate("map.fire('error',{error:Error('Fixture https://example.invalid/style?token=FAKE_MAP_SECRET')})")
 page.wait_for_function("$('mapRescueDetail').textContent.trim().length>0")
 details=page.locator('#mapRescueDetail').inner_text()
 assert 'FAKE_MAP_SECRET' not in details and 'Frame repair' not in details and 'example.invalid' not in details,details
 assert 'Full map' in details,details
 assert page.evaluate('gpsWatch.length===0') and calls==[]
 page.evaluate("AndroidMapHome.connection(true);mapStartupFailed(Error('Fixture https://example.invalid/style?token=FAKE_MAP_SECRET'))")
 assert 'Check your connection' in page.locator('#mapAvailabilityText').text_content()
 assert 'FAKE_MAP_SECRET' not in page.locator('#mapAvailabilityText').text_content()
 ctx.close()

 # The normal map-first Settings control exposes one human-readable, local-only status.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.locator('#settingsOpen').click()
 page.locator('#androidMapCheck summary').click()
 panel=page.locator('#androidMapCheck')
 page.wait_for_function("Array.from(document.querySelectorAll('#androidMapCheck dd'),x=>x.textContent).join('|')==='Online|Visible|No route loaded|Not running'")
 assert panel.is_visible()
 page.evaluate('AndroidMapHome.connection(false)')
 assert panel.locator('dd').all_inner_texts()==['Offline','Visible','No route loaded','Not running']
 page.locator('#settingsClose').click()
 page.locator('#locate').evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1')
 page.evaluate('giveFix(0,101.741)')
 page.locator('#settingsOpen').click()
 assert panel.locator('dd').all_inner_texts()==['Offline','Visible','No route loaded','Position available']
 assert '101.741' not in panel.inner_text()
 assert calls==[] and not errors,errors
 ctx.close()

 # The Android map must resize once per actual viewport change, not once per observer.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.wait_for_timeout(500)
 page.evaluate('''()=>{const raw=map.resize.bind(map),fit=map.fitBounds.bind(map);window.resizeWork=[];window.fitWork=[];map.resize=(...args)=>{const e=map.getContainer();resizeWork.push([e.clientWidth,e.clientHeight]);return raw(...args);};map.fitBounds=(...args)=>{const c=map.getCanvas(),e=map.getContainer();fitWork.push([c.clientWidth,c.clientHeight,e.clientWidth,e.clientHeight]);return fit(...args);};window.resizeMatches=()=>{const c=map.getCanvas(),e=map.getContainer();return c.clientWidth===e.clientWidth&&c.clientHeight===e.clientHeight;};}''')
 page.set_viewport_size({'width':428,'height':930})
 page.wait_for_timeout(500)
 sizes=page.evaluate('resizeWork')
 assert len(sizes)==1 and page.evaluate('resizeMatches()'),sizes
 page.evaluate('''()=>{const points=[[101.683,3.131],[101.704,3.152]];fitLines([points],points[0],points[1]);resizeWork.length=0;fitWork.length=0;}''')
 page.locator('#mapViewBtn').evaluate('(el)=>el.click()')
 page.wait_for_timeout(500)
 sizes=page.evaluate('resizeWork')
 assert sizes and len(sizes)==len({tuple(size) for size in sizes}),sizes
 assert page.evaluate('resizeMatches()&&fitWork.length===1&&fitWork[0][0]===fitWork[0][2]&&fitWork[0][1]===fitWork[0][3]&&gpsWatch.length===0')
 page.locator('#mapViewBtn').evaluate('(el)=>el.click()')
 page.wait_for_timeout(450)
 page.evaluate('resizeWork.length=0')
 grip=page.locator('#sheetSize').bounding_box()
 assert grip, 'sheet resize handle not visible'
 page.mouse.move(grip['x']+grip['width']/2,grip['y']+grip['height']/2)
 page.mouse.down()
 page.mouse.move(grip['x']+grip['width']/2,grip['y']+grip['height']/2-94,steps=14)
 page.mouse.up()
 page.wait_for_timeout(450)
 assert page.evaluate('resizeWork.length>0&&resizeMatches()&&mapReady&&gpsWatch.length===0') and not errors,errors
 page.evaluate('resizeWork.length=0')
 page.set_viewport_size({'width':850,'height':420})
 page.wait_for_timeout(450)
 sizes=page.evaluate('resizeWork')
 assert sizes and len(sizes)==len({tuple(size) for size in sizes}),sizes
 assert page.evaluate('resizeMatches()&&mapReady') and not errors,errors
 assert len(nav)==1
 ctx.close()

 # Existing opt-in Battery saver lowers the backing buffer, not the map size or route/GPS session.
 ctx,page,errors,nav,calls=setup(dpr=3)
 page.wait_for_function('mapReady===true')
 assert page.evaluate("map.getPixelRatio()===3&&Math.abs(map.getCanvas().width-map.getContainer().clientWidth*3)<=1")
 page.locator('#settingsOpen').click()
 page.locator('#journeyTools summary').click()
 page.locator('#jtBattery').check()
 page.wait_for_timeout(350)
 assert page.evaluate("map.getPixelRatio()===1.5&&Math.abs(map.getCanvas().width-map.getContainer().clientWidth*1.5)<=1&&Math.abs(map.getCanvas().height-map.getContainer().clientHeight*1.5)<=1"),page.evaluate('({ratio:map.getPixelRatio(),width:map.getCanvas().width,css:map.getContainer().clientWidth})')
 page.evaluate('''()=>{setMode('drive');const coords=[[101.7,3.1],[101.701,3.105],[101.702,3.11]];const route={provider:'Mapbox',distance:1200,duration:240,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);window.existingMap=map;window.existingRoute=route;MarauderLanes.select(route);MarauderLanes.start();}''')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 # Active navigation hides Settings; invoke the same control's event to test continuity.
 page.locator('#jtBattery').evaluate('(el)=>el.click()')
 page.wait_for_function('map.getPixelRatio()===3&&Math.abs(map.getCanvas().width-map.getContainer().clientWidth*3)<=1')
 assert page.evaluate('map===existingMap&&driveRoutes[0]===existingRoute&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()')
 assert len(nav)==1 and not errors,errors
 ctx.close()

 # A saved Battery saver setting applies on startup; it does not upscale a low-DPR display.
 for dpr in [3,1]:
    ctx,page,errors,nav,calls=setup(dpr=dpr,battery=True)
    page.wait_for_function("mapReady&&$('jtBattery').checked&&map.getPixelRatio()===Math.min(devicePixelRatio,1.5)")
    assert page.evaluate('Math.abs(map.getCanvas().width-map.getContainer().clientWidth*Math.min(devicePixelRatio,1.5))<=1')
    assert not errors,errors
    ctx.close()

 # Exercise native context loss/restoration on the existing cached map and route.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');const coords=[[101.7,3.1],[101.701,3.105],[101.702,3.11]],route={provider:'Mapbox',distance:1200,duration:240,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);ensureDrive();setPreviewRoute('route',{type:'FeatureCollection',features:[{type:'Feature',geometry:{type:'LineString',coordinates:coords},properties:{idx:0,color:'#1769ef',selected:true}}]});window.beforeGraphics=map;window.beforeRoad=route;window.beforeControls=document.querySelectorAll('.maplibregl-ctrl-compass').length;MarauderLanes.select(route);MarauderLanes.start();const c=map.getCanvas();const gl=c.getContext('webgl2');window.loseGL=gl.getExtension('WEBGL_lose_context');window.glLost=0;window.glRestored=0;map.on('webglcontextlost',()=>glLost++);map.on('webglcontextrestored',()=>glRestored++);}''')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate('giveFix(0,101.7);loseGL.loseContext()')
 page.wait_for_function('glLost===1&&!mapReady')
 assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()')
 page.evaluate('AndroidMapHome.connection(false);giveFix(0,101.70005);loseGL.restoreContext()')
 page.wait_for_function('glRestored===1')
 page.wait_for_function('mapReady===true&&navigator.onLine===false',timeout=7500)
 page.evaluate('AndroidMapHome.connection(true)')
 print(page.evaluate('({ready:mapReady,lost:glLost,restored:glRestored,same:map===beforeGraphics,gps:gpsWatch.length,stops:gpsStopped.length,phase:window.__marauderMapFrame.phase,route:!!map.getSource("route")})'),flush=True)
 assert page.evaluate('mapReady&&map===beforeGraphics&&driveRoutes[0]===beforeRoad&&!!map.getSource("route")&&gpsWatch.length===1&&gpsStopped.length===0&&SmartHooks.active()')
 assert page.evaluate('document.querySelectorAll(".maplibregl-ctrl-compass").length===beforeControls')
 assert len(nav)==1 and not errors,errors
 ctx.close()

 # Offline Locate followed immediately by actual guidance controls hands over one GPS watcher.
 for mode in ['road','rail','cycle']:
    ctx,page,errors,nav,calls=setup(cold=True)
    page.wait_for_function('mapReady===true')
    page.evaluate('''()=>{window.gpsTrace=[];const g=navigator.geolocation,start=g.watchPosition,stop=g.clearWatch;g.watchPosition=(ok,err,opts)=>{const id=start(ok,err,opts);gpsTrace.push('start-'+id);return id;};g.clearWatch=id=>{gpsTrace.push('stop-'+id);return stop(id);};}''')
    page.locator('#locate').evaluate('(el)=>el.click()')
    page.wait_for_function('gpsWatch.length===1')
    page.evaluate('giveFix(0,101.7)')
    page.evaluate('''mode=>{
      const coords=[[101.7,3.1],[101.7,3.104],[101.701,3.11]];
      if(mode==='road'){
        setMode('drive');const route={provider:'Mapbox',duration:220,distance:1200,geometry:{coordinates:coords},legs:[{steps:[{name:'Fixture road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]}]}]};driveRoutes=[route];toCoord=coords.at(-1);MarauderLanes.select(route);$('laneOpen').click();$('laneGps').click();
      }else if(mode==='rail'){
        setMode('rail');const leg={kind:'walk',from:'A',to:'B',routeGeometry:coords,walkSteps:[{point:coords[1],instruction:'Continue'}]};TransitGuide.attach({walkingOnly:true,legs:[leg]},$('railRouteResults'),()=>{});$('railRouteResults').querySelector('.transit-guide-start').click();
      }else{
        setMode('drive');selectRoadProfile('cycle');MobilityGuideUI.mount($('routeResults'),{mode:'cycle',from:'A',to:'B',points:coords,steps:[],minutes:8,provider:'fixture',target:coords.at(-1),distance:1.2},{request:()=>{throw Error('Unexpected route lookup');},draw(){}});[...$('routeResults').querySelectorAll('button')].find(x=>x.textContent==='Start GPS guidance').click();
      }
    }''',mode)
    assert page.evaluate("gpsWatch.length===2&&gpsStopped.length===1&&SmartHooks.active()") and page.evaluate('gpsTrace')==['start-1','stop-1','start-2'],(mode,page.evaluate('gpsTrace'))
    page.evaluate('giveFix(0,101.742);giveFix(1,101.70005)')
    assert page.evaluate('!window.__androidGpsMarker&&gpsWatch.length===2&&gpsStopped.length===1&&SmartHooks.active()')
    page.evaluate('''mode=>{if(mode==='road')$('laneClose').click();else if(mode==='rail')$('tgStop').click();else [...$('routeResults').querySelectorAll('button')].find(x=>x.textContent==='Stop GPS guidance').click();}''',mode)
    assert page.evaluate('!SmartHooks.active()&&gpsWatch.length===2&&gpsStopped.length===2')
    page.locator('#locate').evaluate('(el)=>el.click()')
    page.wait_for_function('gpsWatch.length===3')
    assert page.evaluate('gpsTrace')==['start-1','stop-1','start-2','stop-2','start-3']
    assert calls==[] and not errors,errors
    ctx.close()

 # Cycling guidance should retain the route but release GPS while Android is backgrounded.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate('''()=>{setMode('drive');selectRoadProfile('cycle');const c=[[101.7,3.1],[101.702,3.1],[101.706,3.1]],route={mode:'cycle',from:'Fixture A',to:'Fixture B',points:c,steps:[],minutes:9,provider:'Fixture',target:c.at(-1),distance:.7};window.cycleMarkers=[];window.cycleGuide=MobilityGuideUI.mount($('routeResults'),route,{request:()=>{throw Error('Unexpected route lookup');},draw(){},marker(p){cycleMarkers.push(p);}});window.routeBeforePause=cycleGuide.getRoute();}''')
 page.locator('#routeResults .mobility-guide').get_by_text('Start GPS guidance',exact=True).evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate('giveFix(0,101.7002);window.pinBeforePause=JSON.stringify(cycleMarkers.at(-1));AndroidMapHome.pause()')
 assert page.evaluate('gpsStopped.length===1&&gpsStopped[0]===1&&gpsWatch.length===1&&cycleGuide.getRoute()===routeBeforePause&&Array.isArray(cycleMarkers.at(-1))'),page.evaluate('({stops:gpsStopped,watch:gpsWatch.length,active:SmartHooks.active()})')
 assert 'GPS paused' in page.locator('.mobility-guide [role=status]').inner_text()
 page.evaluate('window.markerCount=cycleMarkers.length;giveFix(0,101.7015)')
 assert page.evaluate('cycleMarkers.length===markerCount&&JSON.stringify(cycleMarkers.at(-1))===pinBeforePause')
 page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,value:true});document.dispatchEvent(new Event('visibilitychange'));AndroidMapHome.resume()")
 assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===1')
 page.evaluate("Object.defineProperty(document,'hidden',{configurable:true,value:false});document.dispatchEvent(new Event('visibilitychange'))")
 page.wait_for_function('gpsWatch.length===2&&gpsStopped.length===1&&SmartHooks.active()')
 page.evaluate("AndroidMapHome.resume();document.dispatchEvent(new Event('visibilitychange'));giveFix(1,101.7004)")
 assert page.evaluate('gpsWatch.length===2&&gpsStopped.length===1&&JSON.stringify(cycleMarkers.at(-1))===pinBeforePause')
 page.wait_for_timeout(1100)
 page.evaluate('giveFix(1,101.7005)')
 assert page.evaluate('cycleGuide.getRoute()===routeBeforePause&&Array.isArray(cycleMarkers.at(-1))&&JSON.stringify(cycleMarkers.at(-1))!==pinBeforePause')
 assert 'Matched to route' in page.locator('.mobility-guide [role=status]').inner_text()
 page.locator('#routeResults .mobility-guide').get_by_text('Stop GPS guidance',exact=True).evaluate('(el)=>el.click()')
 page.evaluate("window.closedMarkerCount=cycleMarkers.length;giveFix(1,101.7006);AndroidMapHome.pause();AndroidMapHome.resume();document.dispatchEvent(new Event('visibilitychange'))")
 assert page.evaluate('gpsWatch.length===2&&gpsStopped.length===2&&!SmartHooks.active()&&cycleMarkers.length===closedMarkerCount')
 assert len(nav)==1 and calls==[] and not errors,errors
 ctx.close()

 # Locate should visibly distinguish the last known position from a current reading on the cached map.
 ctx,page,errors,nav,calls=setup(cold=True)
 page.wait_for_function('mapReady===true')
 page.evaluate("()=>{window.geoClock=Date.now();Date.now=()=>geoClock;window.geoFix=(lon,accuracy,ms=1200)=>{geoClock+=ms;giveFix(0,lon,accuracy);};}")
 page.locator('#locate').evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1')
 page.evaluate('geoFix(101.705,7);window.firstPin=window.__androidGpsMarker')
 assert page.evaluate('!!firstPin&&Math.abs(firstPin.getLngLat().lng-101.705)<1e-7')
 page.evaluate('geoFix(101.717,80,-100);geoClock+=100')
 assert page.evaluate('window.__androidGpsMarker===firstPin&&!firstPin.getElement().classList.contains("android-gps-stale")')
 page.evaluate('geoFix(101.717,80)')
 assert page.evaluate('window.__androidGpsMarker===firstPin&&firstPin.getElement().classList.contains("android-gps-stale")&&Math.abs(firstPin.getLngLat().lng-101.705)<1e-7')
 assert 'last known location' in page.locator('#status').inner_text()
 assert page.evaluate('firstPin.getElement().getAttribute("aria-label")==="Last known GPS location"&&getComputedStyle(firstPin.getElement()).filter.includes("opacity(0.58)")')
 page.evaluate('geoFix(101.7053,7)')
 assert page.evaluate('firstPin.getElement().classList.contains("android-gps-stale")&&Math.abs(firstPin.getLngLat().lng-101.705)<1e-7')
 page.evaluate('geoFix(101.7054,7)')
 assert page.evaluate('window.__androidGpsMarker===firstPin&&!firstPin.getElement().classList.contains("android-gps-stale")&&Math.abs(firstPin.getLngLat().lng-101.7054)<1e-7')
 assert 'GPS location found' in page.locator('#status').inner_text()
 page.evaluate('geoClock+=16001')
 page.wait_for_function('firstPin.getElement().classList.contains("android-gps-stale")')
 assert page.evaluate('window.__androidGpsMarker===firstPin&&Math.abs(firstPin.getLngLat().lng-101.7054)<1e-7')
 page.evaluate('AndroidMapHome.pause();geoFix(101.719,5)')
 assert page.evaluate('window.__androidGpsMarker===null&&gpsWatch.length===1&&gpsStopped.length===1') and not errors,errors
 assert calls==[] and len(nav)==1
 ctx.close()

 # With usable cached responses, offline startup must not fail solely because internet is unavailable.
 ctx,page,errors,nav,calls=setup(cold=True)
 page.wait_for_function('mapReady===true',timeout=16000)
 page.locator('#androidGpsFallback').wait_for(state='hidden')
 assert page.evaluate('gpsWatch.length===0')
 page.evaluate('window.cachedMap=map;AndroidMapHome.connection(true);dispatchEvent(new Event("online"))')
 page.wait_for_timeout(650)
 assert len(nav)==1 and len(page.style_attempts)==1 and not page.rescue_attempts
 assert page.evaluate('cachedMap===map&&mapReady') and not errors,errors
 ctx.close()
 # A ready cached map uses the visible Locate control and reports permission there too.
 ctx,page,errors,nav,calls=setup(cold=True)
 page.wait_for_function('mapReady===true')
 page.locator('#locate').evaluate('(el)=>el.click()')
 page.evaluate("gpsWatch[0][1]({code:1,message:'Fixture permission refusal'})")
 assert 'Location permission denied' in page.locator('#status').inner_text()
 assert page.evaluate('gpsStopped.length===1&&mapReady&&gpsWatch.length===1')
 page.locator('#locate').evaluate('(el)=>el.click()')
 page.evaluate('giveFix(1,101.71)')
 assert 'GPS location found' in page.locator('#status').inner_text()
 assert page.evaluate('gpsWatch.length===2&&gpsStopped.length===1&&!!window.__androidGpsMarker') and not errors,errors
 ctx.close()

 # Offline open has a completed failed style request but has not reached the offline deadline.
 ctx,page,errors,nav,calls=setup(cold=True,cached=False,reconnect_fixture=True)
 page.wait_for_function("!!window.__marauderMapFrame?.lastError&&!mapReady&&document.getElementById('mapRetry').hidden")
 page.evaluate('window.preReconnectMap=map;AndroidMapHome.connection(true);dispatchEvent(new Event("online"))')
 page.wait_for_function('mapReady===true',timeout=7500)
 assert len(nav)==1 and len(page.style_attempts)==2 and not page.rescue_attempts
 assert page.evaluate('map===preReconnectMap&&gpsWatch.length===0') and not errors,errors
 ctx.close()

 # GPS can deliver its fix before a usable cached map finishes rendering.
 for state in ("fresh","expired","paused"):
    ctx,page,errors,nav,calls=setup(cold=True,defer_style=True)
    page.locator('#androidGpsStart').click()
    page.wait_for_function('gpsWatch.length===1&&!mapReady')
    page.evaluate("window.delayedClock=Date.now();Date.now=()=>delayedClock;giveFix(0,101.705)")
    assert '101.70500' in page.locator('#androidGpsStatus').inner_text()
    assert page.evaluate('!window.__androidGpsMarker')
    if state=='expired':page.evaluate('delayedClock+=16001')
    if state=='paused':page.evaluate('AndroidMapHome.pause();giveFix(0,101.709)')
    assert len(page.pending_style)==1
    page.pending_style.pop().fulfill(status=200,content_type='application/json',headers={'Access-Control-Allow-Origin':'*'},body=json.dumps(style))
    page.wait_for_function('mapReady===true')
    page.locator('#androidGpsFallback').wait_for(state='hidden')
    if state!="fresh":
       assert page.evaluate('!window.__androidGpsMarker')
    else:
       assert page.evaluate('!!window.__androidGpsMarker'), 'Map ready but accepted GPS fix vanished with the fallback panel'
       page.wait_for_function('Math.abs(map.getCenter().lng-101.705)<1e-6')
       assert page.evaluate('Math.abs(window.__androidGpsMarker.getLngLat().lng-101.705)<1e-7&&window.__androidGpsMarker.getElement().getAttribute("aria-label")==="Current GPS location"')
    assert page.evaluate('gpsWatch.length===1&&gpsStopped.length==='+str(int(state=='paused'))) and len(nav)==1 and calls==[] and not errors,errors
    ctx.close()

 # Losing internet while the online Locate control is waiting transfers ownership to the fallback watcher.
 for reconnect,fail in ((False,False),(True,False),(True,True)):
    ctx,page,errors,nav,calls=setup()
    page.wait_for_function('mapReady===true')
    page.locator('#locate').click()
    page.wait_for_function('gpsOneShots.length===1')
    page.evaluate("window.startedOrigin=$('from').value;AndroidMapHome.connection(false);giveFix(0,101.704)")
    page.wait_for_function('gpsWatch.length===1&&!!window.__androidGpsMarker')
    if reconnect:
       page.evaluate('AndroidMapHome.connection(true)')
       assert page.evaluate('gpsStopped.length===1&&!window.__androidGpsMarker')
    status_before=page.locator('#status').inner_text()
    if fail:page.evaluate("gpsOneShots[0][1]({code:2,message:'Synthetic late online GPS error'})")
    else:page.evaluate("gpsOneShots[0][0]({timestamp:Date.now(),coords:{longitude:101.725,latitude:3.1,accuracy:7}})")
    assert page.evaluate("$('from').value===startedOrigin&&!document.querySelector('.maplibregl-popup')"),'A late online fix changed the origin after disconnection'
    assert page.locator('#status').inner_text()==status_before,'A late online fix or error replaced the current map status'
    if not reconnect:
       assert page.evaluate('window.__androidGpsMarker&&Math.abs(window.__androidGpsMarker.getLngLat().lng-101.704)<1e-7&&gpsStopped.length===0')
       assert page.locator('.maplibregl-marker').count()==1
       page.evaluate('AndroidMapHome.connection(true)')
    assert page.evaluate('gpsWatch.length===1&&gpsStopped.length===1')
    page.locator('#locate').click()
    page.wait_for_function('gpsOneShots.length===2')
    page.evaluate("gpsOneShots[1][0]({timestamp:Date.now(),coords:{longitude:101.707,latitude:3.1,accuracy:7}})")
    page.wait_for_function("$('from').value==='My location'&&Math.abs(fromCoord[0]-101.707)<1e-7")
    assert len(nav)==1 and calls==[] and not errors,errors
    ctx.close()

 # A pending origin GPS request from an existing walking route must not regenerate it after disconnection.
 ctx,page,errors,nav,calls=setup()
 page.wait_for_function('mapReady===true')
 page.evaluate("""async()=>{setMode('drive');selectRoadProfile('walk');$('from').value='Fixture origin';$('to').value='Fixture destination';const o={name:'Fixture origin',coord:[101.7,3.1]},d={name:'Fixture destination',coord:[101.71,3.11]},r={provider:'Fixture',walkProfile:'normal',distance:1.4,minutes:25,coordinates:[o.coord,[101.705,3.105],d.coord],walkSteps:[]};await standaloneWalk(o,d,'normal',null,undefined,r);window.walkOriginRequests=[];const old=JourneyRuntime.request;JourneyRuntime.request=(url,opts)=>{if(!url.endsWith('/routing'))return old(url,opts);const data=JSON.parse(opts.body);walkOriginRequests.push(data);return Promise.resolve(new Response(JSON.stringify({...r,coordinates:[data.from,...r.coordinates.slice(1)]}),{headers:{'content-type':'application/json'}}));};}""")
 start=page.get_by_role('button',name='Start from my location',exact=True)
 start.evaluate('(el)=>el.click()')
 page.wait_for_function('gpsOneShots.length===1')
 page.evaluate("window.oldWalkCard=$('routeResults').firstElementChild;window.oldWalkOrigin=fromCoord;window.markerCountBefore=document.querySelectorAll('.maplibregl-marker').length;AndroidMapHome.connection(false);AndroidMapHome.connection(true);gpsOneShots[0][0]({timestamp:Date.now(),coords:{longitude:101.701,latitude:3.101,accuracy:7}})")
 start.wait_for(state='attached')
 assert page.evaluate("walkOriginRequests.length===0&&$('from').value==='Fixture origin'&&fromCoord===oldWalkOrigin&&$('routeResults').firstElementChild===oldWalkCard&&document.querySelectorAll('.maplibregl-marker').length===markerCountBefore"),page.evaluate("({requests:walkOriginRequests.length,origin:$('from').value})")
 page.evaluate('AndroidMapHome.connection(false)')
 start.evaluate('(el)=>el.click()')
 assert page.evaluate('gpsOneShots.length===1&&walkOriginRequests.length===0')
 page.evaluate('AndroidMapHome.connection(true)')
 start.evaluate('(el)=>el.click()')
 page.wait_for_function('gpsOneShots.length===2')
 page.locator('#routeResults .transit-guide-start').evaluate('(el)=>el.click()')
 page.wait_for_function('gpsWatch.length===1&&SmartHooks.active()')
 page.evaluate("gpsOneShots[1][0]({timestamp:Date.now(),coords:{longitude:101.701,latitude:3.101,accuracy:7}})")
 assert page.evaluate("walkOriginRequests.length===0&&$('from').value==='Fixture origin'&&SmartHooks.active()&&gpsStopped.length===0")
 page.locator('#tgStop').evaluate('(el)=>el.click()')
 page.wait_for_function('!SmartHooks.active()&&gpsStopped.length===1')
 start.evaluate('(el)=>el.click()')
 page.wait_for_function('gpsOneShots.length===3')
 page.evaluate("gpsOneShots[2][0]({timestamp:Date.now(),coords:{longitude:101.701,latitude:3.101,accuracy:7}})")
 page.wait_for_function("walkOriginRequests.length===1&&$('from').value==='My location'&&!!$('routeResults').querySelector('.transit-guide-start')")
 assert page.evaluate('walkOriginRequests[0].from[0]===101.701&&gpsWatch.length===1&&gpsStopped.length===1')
 assert len(nav)==1 and calls==[] and not errors,errors
 ctx.close()

 # Cached data absent: fallback waits for user. Never accept a callback from a stopped watcher.
 ctx,page,errors,nav,calls=setup(cold=True,cached=False)
 page.locator('#androidGpsStart').wait_for()
 assert page.evaluate('gpsWatch.length===0')
 page.locator('#androidGpsStart').click()
 page.evaluate('giveFix(0,101.7)')
 assert '101.70000' in page.locator('#androidGpsStatus').inner_text()
 page.evaluate('AndroidMapHome.pause();giveFix(0,101.72)')
 assert '101.72000' not in page.locator('#androidGpsStatus').inner_text()
 assert page.evaluate('gpsStopped.length===1')
 page.evaluate('AndroidMapHome.resume();giveFix(1,101.725)')
 assert '101.72500' in page.locator('#androidGpsStatus').inner_text()
 # Permission refusal must release GPS and require another explicit tap to restart.
 page.evaluate("gpsWatch[1][1]({code:1,message:'Fixture permission refusal'})")
 assert 'Location permission denied' in page.locator('#androidGpsStatus').inner_text()
 assert page.evaluate('gpsStopped.length===2&&gpsWatch.length===2')
 page.evaluate('AndroidMapHome.pause();AndroidMapHome.resume();giveFix(1,101.73)')
 assert page.evaluate('gpsWatch.length===2')
 assert 'Location permission denied' in page.locator('#androidGpsStatus').inner_text()
 page.locator('#androidGpsStart').click()
 page.evaluate('giveFix(2,101.735)')
 assert '101.73500' in page.locator('#androidGpsStatus').inner_text()
 assert page.evaluate('gpsWatch.length===3&&gpsStopped.length===2')
 assert not errors,errors
 b.close()
print('PASS: map-first entry, cached route/GPS continuity, direct offline route guards, retained transit replan and GPS across reconnection, cancelled late driving/walking/cycling replacements, interrupted initial driving, walking, wheelchair, cycling, motorcycle and timetable searches, retained selected rail-reference GPS, cached cold startup, in-place reconnect, fallback GPS lifecycle and permission refusal, efficient 3D ribbon drawing, bounded driving GPS matching, recovery of optional 3D road detail, compact visible 3D sign caching, safe Android map status, coalesced Android map resizing, opt-in battery rendering resolution, in-place graphics context recovery, one-watcher GPS handoff, cycling GPS foreground lifecycle, clearly labeled last-known Locate position, fresh GPS handoff from the pre-map fallback panel, discarded one-shot Locate results after disconnection, retained the walking preview during stale GPS-origin replacement, clear Android offline search guidance without download prompts, non-overlapping offline mobile controls, cancelled stale Android transit walking-path hydration, preserved prior walking links through a manual refresh, fresh GPS re-centering on a second offline Locate tap, stable offline GPS reacquisition after a silent gap, a clear offline weather panel without indefinite loading, direct Android phone route-card scrolling, station guidance honoring wheelchair preferences, a single current-location pin across connectivity changes, reachable portrait/landscape driving-preview controls, no duplicate pending drive or timetable lookup, and distinct Expand and rescue controls on the homepage.')
