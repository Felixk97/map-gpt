/* APK-only helpers. Never call Amap or start location tracking automatically. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.AndroidOfflineWorkspace=api})(globalThis,()=>{'use strict';
const valid=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite)&&p[0]>=99&&p[0]<=120&&p[1]>=0&&p[1]<=8;
function target(search){const q=new URLSearchParams(search);if(q.getAll('lat').length!==1||q.getAll('lon').length!==1||!q.get('lat')?.trim()||!q.get('lon')?.trim())return null;const p=[Number(q.get('lon')),Number(q.get('lat'))];return valid(p)?p:null;}
function contains(b,p){return Array.isArray(b)&&b.length===4&&b.every(Number.isFinite)&&b[0]<=p[0]&&p[0]<=b[2]&&b[1]<=p[1]&&p[1]<=b[3];}
async function findCoverage(packs,p,{bounds,open,has,limit=12,timeout=2000,parallel=3}={}){
 if(!valid(p)||!Array.isArray(packs)||typeof bounds!=='function'||typeof open!=='function'||typeof has!=='function')return null;
 const cap=(n,def,max)=>Number.isFinite(n)?Math.max(1,Math.min(max,Math.floor(n))):def;
 limit=cap(limit,12,48);timeout=cap(timeout,2000,10000);parallel=cap(parallel,3,4);
 const candidates=[];
 for(const pack of packs){if(!Array.isArray(pack?.chunks))continue;for(const c of pack.chunks){try{if(c&&contains(bounds(c),p))candidates.push({pack,c});}catch{}}}
 candidates.sort((a,b)=>(b.c.mapDetailVersion===2)-(a.c.mapDetailVersion===2));
 let attempted=0;
 // Bound each candidate's entire storage check, not each of its two reads.
 async function verify({pack,c}){let timer,expired=false;try{return await Promise.race([Promise.resolve().then(async()=>{
   if(!await has(pack,c)||expired)return null;attempted++;
   const a=await open(pack,c);return !expired&&a?.profileVersion===2&&Array.isArray(a.features)&&a.features.some(f=>f?.kind==='road')?{pack,chunk:c}:null;
 }),new Promise(resolve=>{timer=setTimeout(()=>{expired=true;resolve(null)},timeout)})]);}catch{return null;}finally{clearTimeout(timer);}}
 const shortlist=candidates.slice(0,limit);
 // Run bounded batches in preference order; a faster low-detail read must not override a valid detailed section.
 for(let i=0;i<shortlist.length;i+=parallel){const results=await Promise.all(shortlist.slice(i,i+parallel).map(verify));const best=results.find(Boolean);if(best)return {...best,attempted};}
 return null;
}
// Expire against the original GPS timestamp, not the arrival time of a delayed callback.
function fixExpiryDelay(f,now=Date.now()){
 if(!Number.isFinite(f?.time)||!Number.isFinite(now)||f.time>now+2000||now-f.time>=15000)return null;
 return Math.min(15000,Math.max(0,f.time+15000-now));
}
function turnDistance(cue){return Number.isFinite(cue?.distance)&&cue.distance>0?Math.max(1,Math.round(cue.distance))+' m':'';}
function heading(f,now=Date.now()){if(!f||!valid(f.coord)||!Number.isFinite(f.time)||f.time>now+1000||now-f.time>10000||!Number.isFinite(f.accuracy)||f.accuracy<=0||f.accuracy>25||!Number.isFinite(f.speed)||f.speed<2||!Number.isFinite(f.heading)||f.heading<0||f.heading>=360)return null;return f.heading;}
// Keep precision compatible with the Android parser, and carry preferences for review only.
function cameraBearing(current,fix,now=Date.now()){
 const next=heading(fix,now);if(next===null)return current;
 if(!Number.isFinite(current))return next;
 const bearing=((current%360)+360)%360;
 const turn=((next-bearing+540)%360)-180;
 if(Math.abs(turn)<3)return bearing;
 return (bearing+Math.max(-32,Math.min(32,turn*.55))+360)%360;
}
// A destination-only review from an explicitly selected saved driving route.
// Never infer the destination from a snapped endpoint or drop a mandatory stop.
function savedOnlineReview(route,saved){
 if(route?.mode!=='drive'||saved?.mode!=='drive'||route.via||saved.via||route.recoveryBlocked||saved.recoveryBlocked||typeof route.id!=='string'||!/^[A-Za-z0-9_-]{1,80}$/.test(route.id)||route.id!==saved.id||!valid(route.target)||!valid(saved.target)||route.target.some((v,i)=>v!==saved.target[i])||roadPreference(route.drivingOptions)!==roadPreference(saved.drivingOptions))return null;
 return onlineURL({mode:'drive',to:saved.target,drivingOptions:saved.drivingOptions});
}
function onlineReviewAvailable(){return nativeConnected===true;}
function roadPreference(p){return p&&typeof p.motorway==='boolean'&&typeof p.allowToll==='boolean'&&(!p.allowToll||p.motorway)?(p.allowToll?'tolls':p.motorway?'avoid-tolls':'local'):'review';}
function decimal(v){return v.toFixed(8).replace(/\.?0+$/,'')||'0';}
function onlineURL(h){if(h?.mode!=='drive'||!valid(h.to))throw Error('Only single-destination driving can transfer to the native planner. Review other journeys manually.');return './online-handoff.html?lat='+decimal(h.to[1])+'&lon='+decimal(h.to[0])+'&roads='+roadPreference(h.drivingOptions);}
// Local completion means all listed sections are present, not verified geographic coverage.
function downloadNext(complete,busy,online){return complete===true&&busy===false&&online===true;}

// Optional provider downloads belong to the current saved-package revision only.
function downloadReviewState(record,selectedId,{busy=false,viewerOpen=false,paused=false,online=false,downloadMode=false}={}){
 const complete=downloadMode===true&&typeof selectedId==='string'&&!!selectedId&&record?.id===selectedId&&record.meta===true&&Number.isSafeInteger(record.total)&&record.total>0&&record.done===record.total;
 return {complete,enabled:complete&&!busy&&!viewerOpen&&!paused&&online===true,terrain:complete&&record.custom===true};
}

// Bounded presence verification; the caller must still check its current selection.
async function verifyDownload(pack,{has,progress,timeout=10000}={}){
 if(!pack||typeof has!=='function'||typeof progress!=='function')return 'unavailable';
 const wait=Number.isFinite(timeout)?Math.max(1,Math.min(30000,timeout)):10000;
 let timer,expired=false;
 try{return await Promise.race([Promise.resolve().then(async()=>{
  if(!await has(pack))return 'changed';if(expired)return 'timeout';
  const p=await progress(pack);if(expired)return 'timeout';
  return p?.complete===true&&Number.isSafeInteger(p.total)&&p.total>0&&p.done===p.total&&p.total===pack.chunks?.length?'ready':'changed';
 }),new Promise(resolve=>{timer=setTimeout(()=>{expired=true;resolve('timeout')},wait)})]);}catch{return 'unavailable';}finally{clearTimeout(timer);}
}
// A single requested fix is for stationary route planning only, not navigation.
function startFix(position,now=Date.now()){
 const c=position?.coords,p=[c?.longitude,c?.latitude];
 if(!valid(p)||!Number.isFinite(position.timestamp)||position.timestamp>now+1000||now-position.timestamp>10000||!Number.isFinite(c.accuracy)||c.accuracy<=0||c.accuracy>15||!Number.isFinite(c.speed)||c.speed<0||c.speed>1)return null;
 return p;
}
function drivingSnapshot(route,destination,fromLabel){
 if(route?.mode!=='drive'||!valid(destination)||!Array.isArray(route.points)||route.points.length<2||!route.points.every(valid))throw Error('Calculate a valid local driving reference route first.');
 const prefs=route.preferences;if(!prefs||typeof prefs.motorway!=='boolean'||typeof prefs.allowToll!=='boolean'||prefs.allowToll&&!prefs.motorway)throw Error('Driving restrictions unavailable. Recalculate the route.');
 return {mode:'drive',from:fromLabel||'Selected start',to:'Selected destination',target:destination.slice(),points:route.points,drivingOptions:{motorway:prefs.motorway,allowToll:prefs.allowToll},provider:'Local mapped reference',steps:[]};
}
// A local schematic only: display exact saved vertices in a bounded corridor, never infer lane geometry.
function drivingView(index,match,fix,now=Date.now()){
 const h=heading(fix,now);if(h===null||match?.state!=='matched'||!Number.isFinite(match.offset)||!Array.isArray(index?.coords)||!Array.isArray(index.offsets)||index.coords.length!==index.offsets.length||index.coords.length<2||!Number.isFinite(index.total)||match.offset<0||match.offset>index.total)return null;
 const offsets=index.offsets,pts=index.coords,lo=Math.max(0,match.offset-100),hi=Math.min(index.total,match.offset+400);
 const lower=d=>{let l=0,r=offsets.length;while(l<r){const m=(l+r)>>1;if(offsets[m]<d)l=m+1;else r=m;}return l;};
 const first=Math.max(0,lower(lo)-1),last=Math.min(pts.length-1,lower(hi));if(last-first>800)return null;
 const angle=h*Math.PI/180,c=Math.cos(angle),s=Math.sin(angle),latScale=111195,lonScale=latScale*Math.cos(fix.coord[1]*Math.PI/180),scale=.55;
 const out=[];for(let i=first;i<=last;i++){const p=pts[i];if(!valid(p))return null;const e=(p[0]-fix.coord[0])*lonScale,n=(p[1]-fix.coord[1])*latScale;out.push([Math.round((160+(e*c-n*s)*scale)*10)/10,Math.round((230-(e*s+n*c)*scale)*10)/10]);}
 return out.length>=2?{points:out,heading:h}:null;
}
// Re-check the original fix timestamp when returning to a suspended map.
function mapFixFresh(f,now=Date.now()){return Number.isFinite(now)&&Number.isFinite(f?.time)&&f.time<=now+1000&&now-f.time<10000;}
// Use only saved cues after a reliable unambiguous forward match. No lane inference.
function mapGuidance(route,match,fix,nav,now=Date.now()){
 if(route?.mode!=='drive'||match?.state!=='near-route'||match.direction==='towards-start'||!Number.isFinite(match.remaining)||match.remaining<0||!valid(fix?.coord)||!Number.isFinite(fix.accuracy)||fix.accuracy<=0||fix.accuracy>25||!mapFixFresh(fix,now)||!nav?.upcoming||!Array.isArray(route.steps))return null;
 if(match.nearEnd)return {title:'Near saved endpoint',detail:'Confirm actual arrival and access.'};
 if(!Number.isFinite(match.offset)||match.offset<0)return null;
 const cue=nav.upcoming(route,match.offset,1)[0];
 return {cue:cue&&Number.isFinite(cue.offset)?{offset:cue.offset,distance:cue.distance,instruction:cue.instruction}:null,title:cue&&turnDistance(cue)?turnDistance(cue)+' · '+cue.instruction:'Follow saved path and local signs',detail:(match.remaining/1000).toFixed(1)+' km remaining · mapped reference'};
}
function previewRouteId(search){
 const ids=new URLSearchParams(search).getAll('previewRoute');
 return ids.length===1&&/^[A-Za-z0-9_-]{1,80}$/.test(ids[0])?ids[0]:null;
}
function reviewHash(route,parking=false){const id=route?.id;return typeof id==='string'&&/^[A-Za-z0-9_-]{1,80}$/.test(id)?(parking?'#parking=':'#open=')+id:'';}
function mapPreviewURL(route){
 if(route?.mode!=='drive'||typeof route.id!=='string'||!/^[A-Za-z0-9_-]{1,80}$/.test(route.id)||!valid(route.points?.[0]))return null;
 return './offline-area.html?previewRoute='+encodeURIComponent(route.id);
}
function mapVoiceGate(){let route=null,lastOffset=-1;return {next(r,g,visible=true){if(r!==route){route=r;lastOffset=-1;}const c=g?.cue;if(!visible||!r||!c||!Number.isFinite(c.offset)||c.offset<=lastOffset||!junctionPreviewAllowed(c,'drive')||c.distance>150)return null;lastOffset=c.offset;return turnDistance(c)+' · '+c.instruction;},reset(){route=null;lastOffset=-1;}};}
const voiceRegions={en:['en-MY','en-GB'],ms:['ms-MY'],zh:['zh-CN','zh-MY','zh-SG']};
function voiceKey(v){return String(v?.voiceURI||`${v?.lang||''}:${v?.name||''}`).slice(0,256);}
function localVoices(voices,lang){
 if(!Object.hasOwn(voiceRegions,lang)||!Array.isArray(voices))return [];
 const seen=new Set();return voices.filter(v=>{
  if(v?.localService!==true||String(v.lang).toLowerCase().split(/[-_]/)[0]!==lang)return false;
  const k=voiceKey(v);if(seen.has(k))return false;seen.add(k);return true;
 });
}
function selectVoice(voices,lang,wanted=''){
 const options=localVoices(voices,lang),regions=voiceRegions[lang]||[];
 return (wanted&&options.find(v=>voiceKey(v)===wanted))||regions.map(code=>options.find(v=>v.lang.replace('_','-').toLowerCase()===code.toLowerCase())).find(Boolean)||options[0]||null;
}
function junctionPreviewAllowed(cue,mode){
 if(!['drive','motorcycle'].includes(mode))return true;
 if(!cue||!Number.isFinite(cue.distance)||cue.distance<=0||cue.distance>180||typeof cue.instruction!=='string')return false;
 // Only explicit provider maneuvers or geometry-derived bends; never a lane or destination claim.
 return /^(mapped path bends (left|right)|sharp reversal in mapped path|turn ((slight|sharp) )?(left|right|uturn)|fork (left|right)|off ramp (left|right)|at roundabout, take exit [1-9][0-9]*)(?:\b|$)/i.test(cue.instruction);
}
let nativeConnected=null;
function onlinePickerAllowed(search){
 const mode=new URLSearchParams(search).getAll('apkDownload');
 return mode.length===1&&mode[0]==='1'&&nativeConnected===true;
}
function connected(browserOnline){return nativeConnected===null?browserOnline===true:nativeConnected;}
function reportConnection(value){if(typeof value!=='boolean'||value===nativeConnected)return false;nativeConnected=value;if(typeof window!=='undefined')window.dispatchEvent(new Event('marauder-native-connectivity'));return true;}
return {verifyDownload,downloadReviewState,savedOnlineReview,onlineReviewAvailable,reviewHash,mapVoiceGate,mapGuidance,mapFixFresh,fixExpiryDelay,turnDistance,junctionPreviewAllowed,localVoices,voiceKey,selectVoice,onlinePickerAllowed,cameraBearing,previewRouteId,mapPreviewURL,connected,reportConnection,valid,target,contains,findCoverage,heading,onlineURL,roadPreference,downloadNext,startFix,drivingSnapshot,drivingView};});
