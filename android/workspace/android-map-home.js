/* Map-first Android mode. No download UI, no route reset on connectivity changes. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AndroidMapHome=api.mount(root);})(globalThis,()=>{'use strict';
function fix(p,now=Date.now()){
 const c=p?.coords,t=p?.timestamp;
 if(!c||!Number.isFinite(t)||t>now+2000||now-t>15000||!Number.isFinite(c.accuracy)||c.accuracy<=0||c.accuracy>50||!Number.isFinite(c.latitude)||!Number.isFinite(c.longitude)||Math.abs(c.latitude)>90||Math.abs(c.longitude)>180)return null;
 return {coord:[c.longitude,c.latitude],accuracy:c.accuracy,time:t,...(Number.isFinite(c.heading)&&c.heading>=0&&c.heading<360&&Number.isFinite(c.speed)&&c.speed>=1?{heading:c.heading}:{})};
}
function transition(previous,next,{ready=false,active=false,route=false,failed=false}={}){
 if(typeof next!=='boolean'||previous===next)return {changed:false,reload:false};
 return {changed:true,reload:previous===false&&next&&failed&&!ready&&!active&&!route};
}
// A bounded foreground fix with immediate lifecycle cancellation, even when the
// GPS provider produces no further callbacks. Never start overlapping watches.
function acquireAccurateFix({geo,current,validate,onRetry=()=>{},clock=globalThis}){
 let ended=false,retrying=false,watchId=null,deadline=null,guard=null,resolve,reject;
 const promise=new Promise((yes,no)=>{resolve=yes;reject=no;});
 const cancel=()=>finish('Location request cancelled. Tap GPS again.');
 function finish(error,value){
  if(ended)return;ended=true;
  clock.clearTimeout(deadline);clock.clearInterval(guard);
  if(watchId!==null){try{geo.clearWatch(watchId);}catch{}watchId=null;}
  error?reject(Error(error)):resolve(value);
 }
 function check(){if(ended)return false;if(!current()){cancel();return false;}return true;}
 function retry(){
  if(retrying||!check())return;
  retrying=true;onRetry();
  try{
   const id=geo.watchPosition(p=>{if(!check())return;const f=validate(p);if(f)finish(null,f);},e=>{
    if(check()&&e?.code===1)finish('Location permission denied. Check Android app permissions.');
   },{enableHighAccuracy:true,maximumAge:0,timeout:15000});
   if(ended){try{geo.clearWatch(id);}catch{}}else watchId=id;
  }catch{finish('GPS unavailable. Check location services and try again.');}
 }
 if(!geo||!current()){finish('GPS unavailable right now. Tap Locate again.');return {promise,cancel};}
 deadline=clock.setTimeout(()=>{if(check())finish('Could not obtain accurate GPS. Move outdoors and tap GPS again.');},24000);
 guard=clock.setInterval(check,250);
 // The JS watchdog also recovers from a WebView that never delivers a timeout.
 const firstDeadline=clock.setTimeout(()=>{if(check())retry();},8000);
 const clean=()=>clock.clearTimeout(firstDeadline);
 promise.then(clean,clean);
 try{geo.getCurrentPosition(p=>{
  if(retrying||!check())return;
  const f=validate(p);if(f)finish(null,f);else retry();
 },e=>{
  if(retrying||!check())return;
  if(e?.code===1)finish('Location permission denied. Check Android app permissions.');else retry();
 },{enableHighAccuracy:true,maximumAge:0,timeout:8000});}catch{retry();}
 return {promise,cancel};
}
// Route results may arrive in several waves (loading, final, alternative).
// A deliberate gesture overrides automatic presentation for that journey only.
function createResultPresentation(){
 let epoch=null,kind=null,revision=0,manualSheet=false,manualScroll=false;
 function same(e,k){return e===epoch&&k===kind;}
 return {
  present(e,k){
   if(epoch!==e||(kind!==null&&kind!==k)){manualSheet=false;manualScroll=false;}epoch=e;kind=k;
   const token=++revision;
   return {token,expand:!manualSheet,scroll:!manualSheet&&!manualScroll};
  },
  manual(e,type){if(epoch!==null&&e<epoch)return;if(e!==epoch){epoch=e;kind=null;manualSheet=false;manualScroll=false;}if(type==='sheet')manualSheet=true;manualScroll=true;revision++;},
  valid(token,e,k){return token===revision&&same(e,k);}
 };
}
// Successful place lookups only: bounded, in-memory, short-lived and location scoped.
function createSearchCache({ttl=30000,max=24,clock=()=>Date.now()}={}){
 const entries=new Map();
 const key=(query,kind,mode,centre)=>JSON.stringify([String(query).trim().toLowerCase(),kind,mode,centre.map(n=>Number(n).toFixed(3))]);
 function get(k){const v=entries.get(k);if(!v)return null;if(clock()-v.at>=ttl||clock()<v.at){entries.delete(k);return null;}entries.delete(k);entries.set(k,v);return v.rows;}
 function put(k,rows){if(!Array.isArray(rows)||!rows.length)return;entries.delete(k);entries.set(k,{at:clock(),rows:rows.slice(0,12)});while(entries.size>max)entries.delete(entries.keys().next().value);}
 return {key,get,put,clear:()=>entries.clear()};
}
// The native bridge protocol is stable across release numbers. This is UI
// detection only; MapHomePolicy still enforces the trusted origin and token.
function isNativeAndroid(ua){return /\bMaraudersMapAndroid\/\d+\b/.test(String(ua||''));}
function mount(w){
 let connected=null,watch=null,last=null,asked=false,paused=false,reloadQueued=false,timer=null,gpsEpoch=0,recenter=null,confirmed=false,permissionDenied=false,permissionPending=false,keyboardVisible=false,permissionToken=0,permissionTimer=null,permissionSnapshot=null;
 const native=isNativeAndroid(w.navigator.userAgent);
 let locateAttempt=null,deferredLocate=null,deferredLocateTimer=null;
 const resultPresentation=createResultPresentation(),searchCache=createSearchCache();let pendingPresentation=null;
 const d=w.document,$=id=>d.getElementById(id),active=()=>!!w.SmartHooks?.active?.();
 const route=()=>{try{return (typeof offlineHandoffSource!=='undefined'&&!!offlineHandoffSource?.button?.isConnected)||(typeof hasTransitJourney!=='undefined'&&!!hasTransitJourney)}catch{return false}};
 const ready=()=>{try{return typeof mapReady!=='undefined'&&mapReady}catch{return false}};
 const failed=()=>!$('mapRetry')?.hidden;
 const online=()=>connected===null?w.navigator.onLine!==false:connected;
 const staleNotice='GPS not current · showing last known location';
 const permissionNotice='Location permission denied. Allow location access in Android settings, then tap Locate again.';
 const status=()=>{const b=$('androidConnection');if(b){b.hidden=online();b.textContent='No internet · GPS and existing route only · map coverage may be incomplete';}};
 const hasFreshFix=()=>!!(confirmed&&last&&last.time<=Date.now()+2000&&Date.now()-last.time<=15000);
 function refreshStatus(){
  if(!$('androidMapCheck')?.open)return;
  const text=(id,value)=>{const el=$(id);if(el&&el.textContent!==value)el.textContent=value;};
  const guiding=active(),anyRoute=route()||(typeof hasTransitJourney!=='undefined'&&!!hasTransitJourney);
  text('androidCheckConnection',online()?'Online':'Offline');
  text('androidCheckMap',ready()?'Visible':failed()?'Not available':'Opening');
  text('androidCheckRoute',guiding?'Guidance shown':anyRoute?'Route preview loaded':'No route loaded');
  text('androidCheckGPS',guiding?'See guidance panel':permissionDenied?'Permission denied':watch===null?'Not running':hasFreshFix()?'Position available':w.__androidGpsMarker?'Last known position':'Waiting for a fix');
 }
 const report=()=>{refreshStatus();const b=$('androidGpsStatus');if(!b)return;const fresh=hasFreshFix();
 b.textContent=permissionDenied?'Location permission denied. Allow location access in Android settings, then tap Use GPS location again.':fresh?'GPS '+last.coord[1].toFixed(5)+', '+last.coord[0].toFixed(5)+' · ±'+Math.round(last.accuracy)+' m':last?'Last known GPS position · no fresh fix':'Waiting for GPS · no location confirmed';};
 function showLastKnown(){
  confirmed=false;
  const marker=w.__androidGpsMarker?.getElement?.();
  if(!marker)return;
  if(!marker.classList.contains('android-gps-stale')){
   w.MapLocationUI?.clear?.(w.__androidGpsMarker);marker.classList.add('android-gps-stale');marker.setAttribute('aria-label','Last known GPS location');marker.title='Last known GPS location';
   const info=$('status');if(ready()&&info)info.textContent=staleNotice;
  }
 }
 function clearMarker(){try{w.__androidGpsMarker?.remove();}catch{}w.__androidGpsMarker=null;const info=$('status');if(info?.textContent===staleNotice)info.textContent='';}
 function stop(){gpsEpoch++;confirmed=false;recenter=null;if(watch!==null){try{w.navigator.geolocation?.clearWatch(watch);}catch{}watch=null;}clearInterval(timer);timer=null;clearMarker();}
 function live(epoch){return epoch===gpsEpoch&&!paused&&!d.hidden&&!active()&&!online();}
 function renderFreshFix(){if(watch===null||paused||d.hidden||online()||active()||!ready()||!hasFreshFix())return;try{if(!w.__androidGpsMarker)w.__androidGpsMarker=new w.maplibregl.Marker(w.MapLocationUI?{element:d.createElement('div')}:{color:'#1769ef'}).setLngLat(last.coord).addTo(map);else w.__androidGpsMarker.setLngLat(last.coord);const marker=w.__androidGpsMarker.getElement();marker.classList.remove('android-gps-stale');marker.setAttribute('aria-label','Current GPS location');marker.title='Current GPS location';w.MapLocationUI?.decorate(w.__androidGpsMarker,last,map);if(recenter){const requested=recenter;recenter=null;if(permissionCurrent(requested)){map.easeTo({center:last.coord,duration:250});return true;}}}catch{}}
 function locateOffline(){recenter=locateSnapshot();start();if(renderFreshFix())gpsNotice('GPS location found · ±'+Math.round(last.accuracy)+' m');report();}
 function expireLocate(filter,now=Date.now()){if(confirmed&&last&&now-last.time>15000){filter?.lost();showLastKnown();}}
 function start(){if(paused||d.hidden||active()||watch!==null||!asked||permissionPending||permissionDenied||online()||!w.navigator.geolocation)return;
 const epoch=++gpsEpoch,filter=w.GPSRecovery?.create();let id;try{id=w.navigator.geolocation.watchPosition(p=>{
   if(!live(epoch))return;
   const now=Date.now();
   if(last&&last.time>now+2000){last=null;filter?.reset();clearMarker();confirmed=false;}
   expireLocate(filter,now);
   if(last&&Number.isFinite(p?.timestamp)&&p.timestamp<=last.time)return;
   const v=fix(p,now);if(!v){filter?.lost();showLastKnown();report();return;}
   const r=filter?.update({...v,accuracy:v.accuracy},now);if(r?.state==='duplicate')return;if(r&&r.state!=='ready'){showLastKnown();report();return;}
   last={...v,coord:r?.coord||v.coord};confirmed=true;report();const info=$('status');if(info&&(info.textContent===permissionNotice||info.textContent===staleNotice))info.textContent='GPS location found · ±'+Math.round(last.accuracy)+' m';
   if(renderFreshFix())gpsNotice('GPS location found · ±'+Math.round(last.accuracy)+' m');
 },err=>{if(!live(epoch))return;if(err?.code===1){permissionDenied=true;asked=false;stop();gpsNotice(permissionNotice,9000);report();const info=$('status');if(ready()&&info)info.textContent=permissionNotice;return;}filter?.lost();showLastKnown();report();},{enableHighAccuracy:true,maximumAge:0,timeout:15000});}catch{if(epoch===gpsEpoch){stop();gpsNotice('GPS unavailable. Check location services and tap GPS again.',9000);report();}return;}
 if(!live(epoch)){try{w.navigator.geolocation.clearWatch(id);}catch{}return;}watch=id;renderFreshFix();
 timer=setInterval(()=>{if(epoch!==gpsEpoch)return;if(!live(epoch))stop();else expireLocate(filter);report();},1500);}
 function update(){status();const box=$('androidGpsFallback');if(box)box.hidden=online()||ready();if(!online()&&!ready()){$('mapAvailabilityTitle').textContent='Map unavailable without internet';$('mapAvailabilityText').textContent='GPS still works. Missing map tiles and new routes need internet.';}if(online()||active())stop();else{start();if(!w.__androidGpsMarker)renderFreshFix();}report();continueDeferredLocate();}
 function connection(value){
 const r=transition(connected,value,{ready:ready(),active:active(),route:route(),failed:failed()});
 if(!r.changed)return;if(!value)cancelLocateFix();connected=value;
 // Native dispatch reaches the same listeners as browser connectivity events.
 // update() is registered for those events; avoid a second GPS/DOM pass.
 try{Object.defineProperty(w.navigator,'onLine',{configurable:true,get:()=>connected});}catch{}
 w.dispatchEvent(new Event(value?'online':'offline'));
 if(r.reload&&!reloadQueued){reloadQueued=true;w.setTimeout(()=>{if(online()&&!ready()&&!active()&&!route()&&failed()&&!paused&&!d.hidden)w.location.reload();else reloadQueued=false;},800);}
 }
 function hideTools(){const hide=e=>{if(e)e.style.setProperty('display','none','important');};
 for(const id of ['offlineMainMap','offlineHandoff','navOfflinePlan','navOfflineAccept','navOfflineKeep','openDownloadedHere','settingsOffline','introReplay','amapPreview','amapDriveSetup'])hide($(id));
 hide($('settingsOffline')?.nextElementSibling);hide($('openDownloadedHere')?.closest('section'));
 for(const e of d.querySelectorAll('[data-settings-jump="settingsOffline"], a[href*="offline-"], a[href*="offline.html"], .availability-note, button[aria-label="Saved routes"]'))hide(e);
 }
 function gpsNotice(message,keep=5000){
  const el=$('androidLocationNotice');if(!el)return;
  el.textContent=message;el.hidden=!message;
  clearTimeout(gpsNotice.timer);if(message&&keep>0)gpsNotice.timer=setTimeout(()=>el.hidden=true,keep);
 }
 function cancelLocateFix(){locateAttempt?.cancel();}
 // Bounded foreground acquisition; never accept a coarse or stale origin.
 function acquireLocateFix(){
  if(!native)return null;
  cancelLocateFix();
  const snapshot=locateSnapshot();
  const attempt=acquireAccurateFix({geo:w.navigator.geolocation,
   current:()=>!paused&&!d.hidden&&!active()&&online()&&permissionCurrent(snapshot),
   validate:p=>{const f=w.SmartTools?.freshFix(p);return f&&f.time<=Date.now()+2000?f:null;},
   onRetry:()=>gpsNotice('Improving GPS accuracy…',0)});
  locateAttempt=attempt;
  const clear=()=>{if(locateAttempt===attempt)locateAttempt=null;};
  attempt.promise.then(clear,clear);
  return attempt.promise;
 }
 function locateSnapshot(){return {mode:activeMode,epoch:locationEpoch,route:routeEpoch,from:$('from').value,to:$('to').value};}
 function permissionCurrent(s){const n=locateSnapshot();return s&&Object.keys(n).every(k=>n[k]===s[k]);}
 function clearDeferredLocate(){deferredLocate=null;clearTimeout(deferredLocateTimer);deferredLocateTimer=null;}
 function continueDeferredLocate(){
  if(!deferredLocate)return;
  if(!online()||paused||d.hidden||active()||!permissionCurrent(deferredLocate)){clearDeferredLocate();return;}
  if(!ready())return;
  clearDeferredLocate();gpsNotice('Getting current location…',12000);locate();
 }
 function clearPermissionRequest(){
  permissionPending=false;clearTimeout(permissionTimer);permissionTimer=null;
  $('locate').disabled=false;$('androidGpsStart').disabled=false;
 }
 function permissionTimeout(){
  if(!permissionPending)return;
  clearPermissionRequest();permissionSnapshot=null;asked=false;
  gpsNotice('Location request did not complete. Tap GPS again or check app permissions.',8000);
 }
 function armPermissionTimer(){clearTimeout(permissionTimer);if(permissionPending&&!paused)permissionTimer=setTimeout(permissionTimeout,20000);}
 function locationPermissionResult(token,ok,message=''){
  if(!permissionPending||token!==permissionToken)return;
  const snapshot=permissionSnapshot;clearPermissionRequest();permissionSnapshot=null;
  if(!ok){permissionDenied=true;asked=false;stop();const info=$('status');if(info)info.textContent=message||permissionNotice;const gps=$('androidGpsStatus');if(gps)gps.textContent=message||permissionNotice;gpsNotice(message||permissionNotice,9000);return;}
  permissionDenied=false;
  // Do not change the origin of a different journey after a permission dialog closes.
  if(active()||!permissionCurrent(snapshot)){asked=false;gpsNotice('Location enabled. Tap GPS again to use it for this journey.');return;}
  gpsNotice(message||'Getting current location…',12000);
  if(!online())locateOffline();
  else if(ready())locate();
  else if(!paused&&!d.hidden){
   clearDeferredLocate();deferredLocate=snapshot;
   gpsNotice('Location enabled. Waiting for the map…',12000);
   deferredLocateTimer=setTimeout(()=>{const stillCurrent=deferredLocate&&permissionCurrent(deferredLocate)&&!paused&&!d.hidden&&!active()&&online();clearDeferredLocate();if(stillCurrent)gpsNotice('Map not ready. Tap GPS again when it opens.',8000);},12000);
  }
 }
 function requestNativeLocation(e){
  e.preventDefault();e.stopImmediatePropagation();if(permissionPending||active())return;
  locationEpoch++;clearDeferredLocate();cancelLocateFix();asked=true;permissionDenied=false;permissionPending=true;permissionSnapshot=locateSnapshot();
  permissionToken=Math.max(Date.now(),permissionToken+1);
  $('locate').disabled=true;$('androidGpsStart').disabled=true;
  const info=$('status');if(info)info.textContent='Checking Android location permission…';
  gpsNotice('Checking location permission…',0);armPermissionTimer();
  // A fixed same-origin main-frame navigation intercepted by the native Activity.
  // The numeric token contains no coordinates or user data.
  try{w.location.assign('/__android_location_permission?request='+permissionToken);}catch{permissionTimeout();}
 }
 const app=()=>d.querySelector('.app'),pane=()=>d.querySelector('.sidebar');
 const phone=()=>w.matchMedia('(max-width:760px), (max-width:1024px) and (pointer:coarse)').matches||native&&w.innerHeight<500;
 const searchField=el=>!!el&&['from','to'].includes(el.id);
 let searchFrame=null;function queueSearchVisible(){if(searchFrame!==null)return;searchFrame=w.requestAnimationFrame(()=>{searchFrame=null;keepSearchVisible();});}
 function keepSearchVisible(){
  const a=app(),field=d.activeElement;
  if(!a||!searchField(field)||active()||!a.classList.contains('android-search-focus'))return;
  const height=w.visualViewport?.height||w.innerHeight;
  if(Number.isFinite(height)&&height>0)a.style.setProperty('--android-visible-height',Math.floor(height)+'px');
  const p=pane();if(!p)return;const r=field.getBoundingClientRect(),box=p.getBoundingClientRect();
  if(r.top<box.top+8)p.scrollTop+=r.top-box.top-8;
  else if(r.bottom>box.bottom-8)p.scrollTop+=r.bottom-box.bottom+8;
 }
 function finishSearch(){
  const a=app();if(!a)return;a.classList.remove('android-search-focus');a.style.removeProperty('--android-visible-height');
  const pending=pendingPresentation;pendingPresentation=null;if(pending&&resultPresentation.valid(pending.token,routeEpoch,pending.kind)&&pending.out.isConnected&&!searchField(d.activeElement)&&!active())w.requestAnimationFrame(()=>{if(resultPresentation.valid(pending.token,routeEpoch,pending.kind)&&!searchField(d.activeElement)&&!active())showRouteResults(pending.out);});
 }
 function keyboard(visible){
  const was=keyboardVisible;keyboardVisible=visible===true;
  if(was&&!keyboardVisible&&searchField(d.activeElement)){d.activeElement.blur();if(typeof closeAllAutocomplete==='function')closeAllAutocomplete();finishSearch();}
  else if(keyboardVisible&&searchField(d.activeElement))queueSearchVisible();
 }
 function showRouteResults(out){
  if(!phone()||!out||!['routeResults','railRouteResults'].includes(out.id)||active())return false;
  const a=app(),p=pane(),epoch=routeEpoch,kind=out.id,decision=resultPresentation.present(epoch,kind);
  if(!decision.expand)return true;
  // Do not dismiss a keyboard that the user reopened while results were loading.
  if(searchField(d.activeElement)){pendingPresentation={out,epoch,kind,token:decision.token};return true;}
  pendingPresentation=null;finishSearch();
  a.classList.remove('map-expanded');a.style.removeProperty('--rc79-sheet');a.classList.add('details-expanded');
  const b=$('sheetSize');b.setAttribute('aria-pressed','true');b.setAttribute('aria-label','Show more map');b.querySelector('span').textContent='Show more map';
  $('mapViewBtn').textContent='Expand map';$('mapViewBtn').setAttribute('aria-expanded','false');
  w.requestAnimationFrame(()=>{
   if(!resultPresentation.valid(decision.token,routeEpoch,kind)||!out.isConnected||active()||!a.classList.contains('details-expanded')||a.classList.contains('map-expanded')||searchField(d.activeElement)||!out.getClientRects().length)return;
   syncAndroidMapResize();
   if(decision.scroll){const grip=$('sheetSize').getBoundingClientRect().height;p.scrollTop=Math.max(0,out.getBoundingClientRect().top-p.getBoundingClientRect().top+p.scrollTop-grip-8);}
   if(mapReady&&lastFit)fitLines(...lastFit);
  });
  return true;
 }
 function handleBack(){
  const dialog=$('settingsDialog');if(dialog?.open){dialog.close();return true;}
  if(active())return false;
  const a=app();if(!a)return false;
  if(searchField(d.activeElement)||a.classList.contains('android-search-focus')){
   pendingPresentation=null;
   if(searchField(d.activeElement))d.activeElement.blur();
   for(const id of ['fromSuggestions','toSuggestions'])$(id)?.classList.remove('show');
   if(typeof closeAllAutocomplete==='function')closeAllAutocomplete();
   finishSearch();return true;
  }
  if(a.classList.contains('map-expanded')||a.classList.contains('details-expanded')||a.style.getPropertyValue('--rc79-sheet')){
   resultPresentation.manual(routeEpoch,'sheet');
   a.classList.remove('map-expanded','details-expanded');a.style.removeProperty('--rc79-sheet');
   const b=$('sheetSize');b.setAttribute('aria-pressed','false');b.setAttribute('aria-label','Expand journey details');b.querySelector('span').textContent='Expand journey details';
   $('mapViewBtn').textContent='Expand map';$('mapViewBtn').setAttribute('aria-expanded','false');
   // No route recalculation or GPS changes; just reveal the existing map and search panel.
   w.requestAnimationFrame(()=>{if(typeof syncAndroidMapResize==='function')syncAndroidMapResize();});
   return true;
  }
  return false;
 }
 function init(){hideTools();$('settingsOpen')?.addEventListener('click',refreshStatus,true);$('androidMapCheck')?.addEventListener('toggle',refreshStatus);
 // Only genuine user gestures (not our own programmatic scroll) suspend auto presentation.
 for(const id of ['sheetSize','mapViewBtn']){
  $(id)?.addEventListener('pointerdown',()=>resultPresentation.manual(routeEpoch,'sheet'),true);
  $(id)?.addEventListener('click',()=>resultPresentation.manual(routeEpoch,'sheet'),true);
 }
 pane()?.addEventListener('wheel',()=>resultPresentation.manual(routeEpoch,'scroll'),{passive:true});
 pane()?.addEventListener('touchmove',()=>resultPresentation.manual(routeEpoch,'scroll'),{passive:true});
 d.addEventListener('click',e=>{if(online()&&e.target.closest?.('#routeBtn,#railRouteBtn')&&searchField(d.activeElement)){d.activeElement.blur();finishSearch();}},true);
 $('locate')?.addEventListener('click',e=>{if(native){requestNativeLocation(e);return;}asked=true;permissionDenied=false;if(!online()){e.preventDefault();e.stopImmediatePropagation();locateOffline();}},true);
 $('androidGpsStart')?.addEventListener('click',e=>{if(native){requestNativeLocation(e);return;}asked=true;permissionDenied=false;locateOffline();});
 d.addEventListener('focusin',e=>{if(!searchField(e.target)||active()||(!phone()&&!native))return;const a=app();a.classList.add('android-search-focus');queueSearchVisible();});
 // Keep the search viewport stable between pointer-down and the suggestion click.
 d.addEventListener('pointerdown',e=>{if(e.target.closest?.('.suggestion[role="option"]')&&searchField(d.activeElement))e.preventDefault();},true);
 d.addEventListener('click',e=>{if(e.target.closest?.('.suggestion[role="option"]')){if(searchField(d.activeElement))d.activeElement.blur();finishSearch();}});
 d.addEventListener('focusout',()=>w.requestAnimationFrame(()=>{if(!searchField(d.activeElement))finishSearch();}));
 w.visualViewport?.addEventListener('resize',()=>queueSearchVisible());
 w.addEventListener('resize',()=>queueSearchVisible());
 w.addEventListener('marauder-map-ready',update);w.addEventListener('marauder-map-failed',update);w.addEventListener('online',update);w.addEventListener('offline',update);
 d.addEventListener('visibilitychange',()=>{if(d.hidden){clearDeferredLocate();cancelLocateFix();stop();}else update();});
 d.addEventListener('click',e=>{if(online()||!e.target.closest?.('#routeBtn,#railRouteBtn'))return;e.preventDefault();e.stopImmediatePropagation();const b=$('androidConnection');if(b)b.textContent='No internet · existing route retained; reconnect to calculate a new route';},true);
 const hideRouteTools=()=>{for(const e of d.querySelectorAll('#routeResults button,#railRouteResults button'))if(/^Save offline$|^Save journey for offline reference$|^Save to offline journey library$|^Open.*(?:Android|native).*navigation$/i.test(e.textContent.trim()))e.style.setProperty('display','none','important');};
 const observer=new MutationObserver(hideRouteTools);for(const id of ['routeResults','railRouteResults'])if($(id))observer.observe($(id),{childList:true,subtree:true});hideRouteTools();update();}
 if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',init,{once:true});else init();
 return {searchCache,connection,keyboard,locationPermissionResult,showRouteResults,gpsNotice,acquireLocateFix,handleBack,releaseLocateGPS(){clearDeferredLocate();cancelLocateFix();if(watch!==null){stop();report();}},pause(){paused=true;clearDeferredLocate();cancelLocateFix();clearTimeout(permissionTimer);stop();w.dispatchEvent(new Event('marauder-android-pause'));refreshStatus();},resume(){paused=false;armPermissionTimer();w.dispatchEvent(new Event('marauder-android-resume'));update();}};
}
return {isNativeAndroid,fix,transition,acquireAccurateFix,createResultPresentation,createSearchCache,mount};});
