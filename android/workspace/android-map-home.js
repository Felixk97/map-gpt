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
 let connected=null,watch=null,last=null,asked=false,paused=false,reloadQueued=false,timer=null;
 const d=w.document,$=id=>d.getElementById(id),active=()=>!!w.SmartHooks?.active?.();
 const route=()=>{try{return typeof offlineHandoffSource!=='undefined'&&!!offlineHandoffSource?.button?.isConnected}catch{return false}};
 const ready=()=>{try{return typeof mapReady!=='undefined'&&mapReady}catch{return false}};
 const failed=()=>!$('mapRetry')?.hidden;
 const online=()=>connected===null?w.navigator.onLine!==false:connected;
 const status=()=>{const b=$('androidConnection');if(b){b.hidden=online();b.textContent='No internet · GPS and existing route only · map coverage may be incomplete';}};
 const report=()=>{const b=$('androidGpsStatus');if(!b)return;const fresh=last&&Date.now()-last.time<=15000;
 b.textContent=fresh?'GPS '+last.coord[1].toFixed(5)+', '+last.coord[0].toFixed(5)+' · ±'+Math.round(last.accuracy)+' m':last?'Last known GPS position · signal weak or stale':'Waiting for GPS · no location confirmed';};
 function stop(){if(watch!==null){w.navigator.geolocation?.clearWatch(watch);watch=null;}clearInterval(timer);timer=null;}
 function start(){if(paused||active()||watch!==null||!asked||online()||!w.navigator.geolocation)return;
 const filter=w.GPSRecovery?.create();watch=w.navigator.geolocation.watchPosition(p=>{const v=fix(p);if(!v){filter?.lost();report();return;}const r=filter?.update({...v,accuracy:v.accuracy},Date.now());if(r&&r.state!=='ready'){report();return;}last={...v,coord:r?.coord||v.coord};report();try{if(ready()&&!active()){if(!w.__androidGpsMarker)w.__androidGpsMarker=new w.maplibregl.Marker({color:'#1769ef'}).setLngLat(last.coord).addTo(map);else w.__androidGpsMarker.setLngLat(last.coord);}}catch{}},()=>{filter?.lost();report();},{enableHighAccuracy:true,maximumAge:0,timeout:15000});timer=setInterval(()=>{if(active()||online()||paused)stop();report();},1000);}
 function update(){status();const box=$('androidGpsFallback');if(box)box.hidden=online()||ready();if(!online()&&!ready()){$('mapAvailabilityTitle').textContent='Map unavailable without internet';$('mapAvailabilityText').textContent='GPS still works. Missing map tiles and new routes need internet.';}if(online()||active())stop();else start();report();}
 function connection(value){
 const r=transition(connected,value,{ready:ready(),active:active(),route:route(),failed:failed()});
 if(!r.changed)return;connected=value;
 try{Object.defineProperty(w.navigator,'onLine',{configurable:true,get:()=>connected});}catch{}
 w.dispatchEvent(new Event(value?'online':'offline'));update();
 if(r.reload&&!reloadQueued){reloadQueued=true;w.setTimeout(()=>{if(online()&&!ready()&&!active()&&!route()&&failed())w.location.reload();else reloadQueued=false;},500);}
 }
 function hideTools(){const hide=e=>{if(e)e.style.setProperty('display','none','important');};
 for(const id of ['offlineMainMap','offlineHandoff','navOfflinePlan','navOfflineAccept','navOfflineKeep','openDownloadedHere','settingsOffline','introReplay','amapPreview','amapDriveSetup'])hide($(id));
 hide($('settingsOffline')?.nextElementSibling);hide($('openDownloadedHere')?.closest('section'));
 for(const e of d.querySelectorAll('[data-settings-jump="settingsOffline"], a[href*="offline-"], a[href*="offline.html"], .availability-note'))hide(e);
 }
 function init(){hideTools();$('locate')?.addEventListener('click',()=>{asked=true;if(!online())start();},true);
 $('androidGpsStart')?.addEventListener('click',()=>{asked=true;start();report();});
 w.addEventListener('marauder-map-ready',update);w.addEventListener('marauder-map-failed',update);w.addEventListener('online',update);w.addEventListener('offline',update);
 d.addEventListener('visibilitychange',()=>{if(d.hidden)stop();else update();});
 d.addEventListener('click',e=>{if(online()||!e.target.closest?.('#routeBtn,#railRouteBtn'))return;e.preventDefault();e.stopImmediatePropagation();const b=$('androidConnection');if(b)b.textContent='No internet · existing route retained; reconnect to calculate a new route';},true);
 const hideRouteTools=()=>{for(const e of d.querySelectorAll('#routeResults button,#railRouteResults button'))if(/^Save offline$|^Open.*(?:Android|native).*navigation$/i.test(e.textContent.trim()))e.style.setProperty('display','none','important');};
 const observer=new MutationObserver(hideRouteTools);for(const id of ['routeResults','railRouteResults'])if($(id))observer.observe($(id),{childList:true,subtree:true});hideRouteTools();update();}
 if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',init,{once:true});else init();
 return {connection,pause(){paused=true;stop();},resume(){paused=false;update();}};
}
return {fix,transition,mount};});
