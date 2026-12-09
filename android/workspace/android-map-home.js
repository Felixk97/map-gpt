/* Map-first Android mode. No download UI, no route reset on connectivity changes. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AndroidMapHome=api.mount(root);})(globalThis,()=>{'use strict';
function fix(p,now=Date.now()){
 const c=p?.coords,t=p?.timestamp;
 if(!c||!Number.isFinite(t)||t>now+2000||now-t>15000||!Number.isFinite(c.accuracy)||c.accuracy<=0||c.accuracy>50||!Number.isFinite(c.latitude)||!Number.isFinite(c.longitude)||Math.abs(c.latitude)>90||Math.abs(c.longitude)>180)return null;
 return {coord:[c.longitude,c.latitude],accuracy:c.accuracy,time:t};
}
function transition(previous,next,{ready=false,active=false,route=false,failed=false}={}){
 if(typeof next!=='boolean'||previous===next)return {changed:false,reload:false};
 return {changed:true,reload:previous===false&&next&&failed&&!ready&&!active&&!route};
}
function mount(w){
 let connected=null,watch=null,last=null,asked=false,paused=false,reloadQueued=false,timer=null,gpsEpoch=0,recenter=false,confirmed=false,permissionDenied=false,permissionPending=false,keyboardVisible=false,permissionToken=0,permissionTimer=null,permissionSnapshot=null;
 const native=/MaraudersMapAndroid\/174\b/.test(w.navigator.userAgent||'');
 let locateAttempt=null;
 const d=w.document,$=id=>d.getElementById(id),active=()=>!!w.SmartHooks?.active?.();
 const route=()=>{try{return typeof offlineHandoffSource!=='undefined'&&!!offlineHandoffSource?.button?.isConnected}catch{return false}};
 const ready=()=>{try{return typeof mapReady!=='undefined'&&mapReady}catch{return false}};
 const failed=()=>!$('mapRetry')?.hidden;
 const online=()=>connected===null?w.navigator.onLine!==false:connected;
 const staleNotice='GPS not current · showing last known location';
 const permissionNotice='Location permission denied. Allow location access in Android settings, then tap Locate again.';
 const status=()=>{const b=$('androidConnection');if(b){b.hidden=online();b.textContent='No internet · GPS and existing route only · map coverage may be incomplete';}};
 const hasFreshFix=()=>!!(confirmed&&last&&Date.now()-last.time<=15000);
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
   marker.classList.add('android-gps-stale');marker.setAttribute('aria-label','Last known GPS location');marker.title='Last known GPS location';
   const info=$('status');if(ready()&&info)info.textContent=staleNotice;
  }
 }
 function clearMarker(){try{w.__androidGpsMarker?.remove();}catch{}w.__androidGpsMarker=null;const info=$('status');if(info?.textContent===staleNotice)info.textContent='';}
 function stop(){gpsEpoch++;confirmed=false;if(watch!==null){w.navigator.geolocation?.clearWatch(watch);watch=null;}clearInterval(timer);timer=null;clearMarker();}
 function live(epoch){return epoch===gpsEpoch&&!paused&&!d.hidden&&!active()&&!online();}
 function renderFreshFix(){if(watch===null||paused||d.hidden||online()||active()||!ready()||!hasFreshFix())return;try{if(!w.__androidGpsMarker)w.__androidGpsMarker=new w.maplibregl.Marker({color:'#1769ef'}).setLngLat(last.coord).addTo(map);else w.__androidGpsMarker.setLngLat(last.coord);const marker=w.__androidGpsMarker.getElement();marker.classList.remove('android-gps-stale');marker.setAttribute('aria-label','Current GPS location');marker.title='Current GPS location';if(recenter){recenter=false;map.easeTo({center:last.coord,duration:250});}}catch{}}
 function start(){if(paused||d.hidden||active()||watch!==null||!asked||permissionPending||permissionDenied||online()||!w.navigator.geolocation)return;
 const epoch=++gpsEpoch,filter=w.GPSRecovery?.create();watch=w.navigator.geolocation.watchPosition(p=>{
   if(!live(epoch))return;
   if(last&&Number.isFinite(p?.timestamp)&&p.timestamp<=last.time)return;
   const v=fix(p);if(!v){filter?.lost();showLastKnown();report();return;}
   const r=filter?.update({...v,accuracy:v.accuracy},Date.now());if(r&&r.state!=='ready'){showLastKnown();report();return;}
   last={...v,coord:r?.coord||v.coord};confirmed=true;report();const info=$('status');if(info&&(info.textContent===permissionNotice||info.textContent===staleNotice))info.textContent='GPS location found · ±'+Math.round(last.accuracy)+' m';
   renderFreshFix();
 },err=>{if(!live(epoch))return;if(err?.code===1){permissionDenied=true;stop();report();const info=$('status');if(ready()&&info)info.textContent=permissionNotice;return;}filter?.lost();showLastKnown();report();},{enableHighAccuracy:true,maximumAge:0,timeout:15000});
 timer=setInterval(()=>{if(!live(epoch))stop();else if(last&&Date.now()-last.time>15000)showLastKnown();report();},1000);}
 function update(){status();const box=$('androidGpsFallback');if(box)box.hidden=online()||ready();if(!online()&&!ready()){$('mapAvailabilityTitle').textContent='Map unavailable without internet';$('mapAvailabilityText').textContent='GPS still works. Missing map tiles and new routes need internet.';}if(online()||active())stop();else{start();if(!w.__androidGpsMarker)renderFreshFix();}report();}
 function connection(value){
 const r=transition(connected,value,{ready:ready(),active:active(),route:route(),failed:failed()});
 if(!r.changed)return;if(!value)cancelLocateFix();connected=value;
 try{Object.defineProperty(w.navigator,'onLine',{configurable:true,get:()=>connected});}catch{}
 w.dispatchEvent(new Event(value?'online':'offline'));update();
 if(r.reload&&!reloadQueued){reloadQueued=true;w.setTimeout(()=>{if(online()&&!ready()&&!active()&&!route()&&failed())w.location.reload();else reloadQueued=false;},500);}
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
  return new Promise((resolve,reject)=>{
   const geo=w.navigator.geolocation;
   if(!geo||paused||d.hidden||active()||!online()){reject(Error('GPS unavailable right now. Tap Locate again.'));return;}
   let ended=false,retrying=false,watchId=null,deadline=null;
   const snapshot=locateSnapshot();
   const current=()=>!paused&&!d.hidden&&!active()&&online()&&permissionCurrent(snapshot);
   const finish=(error,value)=>{
    if(ended)return;ended=true;clearTimeout(deadline);
    if(watchId!==null)geo.clearWatch(watchId);
    if(locateAttempt===attempt)locateAttempt=null;
    error?reject(Error(error)):resolve(value);
   };
   const attempt={cancel:()=>finish('Location request cancelled. Tap GPS again.')};
   locateAttempt=attempt;
   const good=p=>{const f=w.SmartTools?.freshFix(p);return f&&f.time<=Date.now()+2000?f:null;};
   const retry=()=>{
    if(ended||retrying)return;
    if(!current()){attempt.cancel();return;}
    retrying=true;gpsNotice('Improving GPS accuracy…',0);
    try{
     const id=geo.watchPosition(p=>{
      if(ended)return;
      if(!current()){attempt.cancel();return;}
      const f=good(p);if(f)finish(null,f);
     },e=>{if(!ended&&e?.code===1)finish('Location permission denied. Check Android app permissions.');},
     {enableHighAccuracy:true,maximumAge:0,timeout:15000});
     if(ended)geo.clearWatch(id);else watchId=id;
    }catch{finish('GPS unavailable. Check location services and try again.');}
   };
   deadline=setTimeout(()=>finish('Could not obtain accurate GPS. Move outdoors and tap GPS again.'),24000);
   try{geo.getCurrentPosition(p=>{
    if(ended||retrying)return;
    if(!current()){attempt.cancel();return;}
    const f=good(p);if(f)finish(null,f);else retry();
   },e=>{
    if(ended||retrying)return;
    if(e?.code===1)finish('Location permission denied. Check Android app permissions.');else retry();
   },{enableHighAccuracy:true,maximumAge:0,timeout:8000});}
   catch{retry();}
  });
 }
 function locateSnapshot(){return {mode:activeMode,epoch:locationEpoch,route:routeEpoch,from:$('from').value,to:$('to').value};}
 function permissionCurrent(s){const n=locateSnapshot();return s&&Object.keys(n).every(k=>n[k]===s[k]);}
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
  if(!ok){permissionDenied=true;asked=false;const info=$('status');if(info)info.textContent=message||permissionNotice;const gps=$('androidGpsStatus');if(gps)gps.textContent=message||permissionNotice;gpsNotice(message||permissionNotice,9000);return;}
  permissionDenied=false;
  // Do not change the origin of a different journey after a permission dialog closes.
  if(active()||!permissionCurrent(snapshot)){asked=false;gpsNotice('Location enabled. Tap GPS again to use it for this journey.');return;}
  gpsNotice(message||'Getting current location…',12000);
  if(!online()){recenter=true;start();report();}
  else if(ready())locate();
 }
 function requestNativeLocation(e){
  e.preventDefault();e.stopImmediatePropagation();if(permissionPending||active())return;
  cancelLocateFix();asked=true;permissionDenied=false;permissionPending=true;permissionSnapshot=locateSnapshot();
  permissionToken=Math.max(Date.now(),permissionToken+1);
  $('locate').disabled=true;$('androidGpsStart').disabled=true;
  const info=$('status');if(info)info.textContent='Checking Android location permission…';
  gpsNotice('Checking location permission…',0);armPermissionTimer();
  // A fixed same-origin main-frame navigation intercepted by the native Activity.
  // The numeric token contains no coordinates or user data.
  try{w.location.assign('/__android_location_permission?request='+permissionToken);}catch{permissionTimeout();}
 }
 const app=()=>d.querySelector('.app'),pane=()=>d.querySelector('.sidebar');
 const phone=()=>w.matchMedia('(max-width:760px), (max-width:1024px) and (pointer:coarse) and (orientation:portrait)').matches;
 const searchField=el=>!!el&&['from','to'].includes(el.id);
 function keepSearchVisible(){
  const a=app(),field=d.activeElement;
  if(!a||!searchField(field)||active()||!a.classList.contains('android-search-focus'))return;
  const height=w.visualViewport?.height||w.innerHeight;
  if(Number.isFinite(height)&&height>0)a.style.setProperty('--android-visible-height',Math.floor(height)+'px');
  const p=pane(),r=field.getBoundingClientRect(),box=p.getBoundingClientRect();
  if(r.top<box.top+8)p.scrollTop+=r.top-box.top-8;
  else if(r.bottom>box.bottom-8)p.scrollTop+=r.bottom-box.bottom+8;
 }
 function finishSearch(){
  const a=app();if(!a)return;a.classList.remove('android-search-focus');a.style.removeProperty('--android-visible-height');
 }
 function keyboard(visible){
  const was=keyboardVisible;keyboardVisible=visible===true;
  if(was&&!keyboardVisible&&searchField(d.activeElement)){d.activeElement.blur();finishSearch();}
  else if(keyboardVisible&&searchField(d.activeElement))w.requestAnimationFrame(keepSearchVisible);
 }
 function showRouteResults(out){
  if(!phone()||!out||!['routeResults','railRouteResults'].includes(out.id)||active())return false;
  const a=app(),p=pane();if(searchField(d.activeElement))d.activeElement.blur();finishSearch();
  a.classList.remove('map-expanded');a.style.removeProperty('--rc79-sheet');a.classList.add('details-expanded');
  const b=$('sheetSize');b.setAttribute('aria-pressed','true');b.setAttribute('aria-label','Show more map');b.querySelector('span').textContent='Show more map';
  $('mapViewBtn').textContent='Expand map';$('mapViewBtn').setAttribute('aria-expanded','false');
  w.requestAnimationFrame(()=>{if(!out.isConnected||active()||!a.classList.contains('details-expanded')||!out.getClientRects().length)return;syncAndroidMapResize();const grip=$('sheetSize').getBoundingClientRect().height;p.scrollTop=Math.max(0,out.getBoundingClientRect().top-p.getBoundingClientRect().top+p.scrollTop-grip-8);if(mapReady&&lastFit)fitLines(...lastFit);});
  return true;
 }
 function init(){hideTools();$('settingsOpen')?.addEventListener('click',refreshStatus,true);$('androidMapCheck')?.addEventListener('toggle',refreshStatus);
 $('locate')?.addEventListener('click',e=>{if(native){requestNativeLocation(e);return;}asked=true;permissionDenied=false;if(!online()){e.preventDefault();e.stopImmediatePropagation();recenter=true;start();}},true);
 $('androidGpsStart')?.addEventListener('click',e=>{if(native){requestNativeLocation(e);return;}asked=true;permissionDenied=false;recenter=true;start();report();});
 d.addEventListener('focusin',e=>{if(!searchField(e.target)||active()||(!phone()&&!native))return;const a=app();a.classList.add('android-search-focus');w.requestAnimationFrame(keepSearchVisible);});
 // Keep the search viewport stable between pointer-down and the suggestion click.
 d.addEventListener('pointerdown',e=>{if(e.target.closest?.('.suggestion[role="option"]')&&searchField(d.activeElement))e.preventDefault();},true);
 d.addEventListener('click',e=>{if(e.target.closest?.('.suggestion[role="option"]')){if(searchField(d.activeElement))d.activeElement.blur();finishSearch();}});
 d.addEventListener('focusout',()=>w.requestAnimationFrame(()=>{if(!searchField(d.activeElement))finishSearch();}));
 w.visualViewport?.addEventListener('resize',()=>w.requestAnimationFrame(keepSearchVisible));
 w.addEventListener('resize',()=>w.requestAnimationFrame(keepSearchVisible));
 w.addEventListener('marauder-map-ready',update);w.addEventListener('marauder-map-failed',update);w.addEventListener('online',update);w.addEventListener('offline',update);
 d.addEventListener('visibilitychange',()=>{if(d.hidden){cancelLocateFix();stop();}else update();});
 d.addEventListener('click',e=>{if(online()||!e.target.closest?.('#routeBtn,#railRouteBtn'))return;e.preventDefault();e.stopImmediatePropagation();const b=$('androidConnection');if(b)b.textContent='No internet · existing route retained; reconnect to calculate a new route';},true);
 const hideRouteTools=()=>{for(const e of d.querySelectorAll('#routeResults button,#railRouteResults button'))if(/^Save offline$|^Save journey for offline reference$|^Save to offline journey library$|^Open.*(?:Android|native).*navigation$/i.test(e.textContent.trim()))e.style.setProperty('display','none','important');};
 const observer=new MutationObserver(hideRouteTools);for(const id of ['routeResults','railRouteResults'])if($(id))observer.observe($(id),{childList:true,subtree:true});hideRouteTools();update();}
 if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',init,{once:true});else init();
 return {connection,keyboard,locationPermissionResult,showRouteResults,gpsNotice,acquireLocateFix,releaseLocateGPS(){cancelLocateFix();if(watch!==null){stop();report();}},pause(){paused=true;cancelLocateFix();clearTimeout(permissionTimer);stop();w.dispatchEvent(new Event('marauder-android-pause'));refreshStatus();},resume(){paused=false;armPermissionTimer();w.dispatchEvent(new Event('marauder-android-resume'));update();}};
}
return {fix,transition,mount};});
