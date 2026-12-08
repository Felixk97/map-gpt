(function(root,factory){const api=factory(typeof module==='object'&&module.exports?require('./smart-tools'):root.SmartTools);if(typeof module==='object'&&module.exports)module.exports=api;else root.OfflineCues=api})(globalThis,S=>{'use strict';
function bearing(a,b){const rad=Math.PI/180,lat=(a[1]+b[1])*rad/2;return Math.atan2((b[0]-a[0])*Math.cos(lat),b[1]-a[1])/rad;}
function cues(r){
 if(!Array.isArray(r?.points)||r.points.length<2||r.points.length>100000||!r.points.every(S.point))return [];
 const p=r.points,offsets=[0],steps=[];for(let i=1;i<p.length;i++)offsets.push(offsets[i-1]+S.dist(p[i-1],p[i]));
 const total=offsets.at(-1);if(!Number.isFinite(total)||total<1)return [];
 function sample(d){let lo=0,hi=p.length-1;while(lo+1<hi){const m=(lo+hi)>>1;if(offsets[m]<=d)lo=m;else hi=m;}const span=offsets[hi]-offsets[lo],f=span?Math.max(0,Math.min(1,(d-offsets[lo])/span)):0;return p[lo].map((v,k)=>v+(p[hi][k]-v)*f);}
 let last=-Infinity,lastType='',truncated=false;
 for(let i=1;i<p.length-1;i++){
  if(offsets[i]===offsets[i-1])continue;
  const a=S.dist(p[i-1],p[i])<3?sample(Math.max(0,offsets[i]-8)):p[i-1],b=S.dist(p[i],p[i+1])<3?sample(Math.min(total,offsets[i]+8)):p[i+1];
  const d=S.dist(a,p[i])>=3&&S.dist(p[i],b)>=3?((bearing(p[i],b)-bearing(a,p[i])+540)%360)-180:0;
  const change=!!(r.labels?.[i]&&r.labels?.[i-1]&&r.labels[i]!==r.labels[i-1]);
  if(Math.abs(d)<35&&!change)continue;
  const type=Math.abs(d)>=150?'reverse':Math.abs(d)>=35?(d>0?'right':'left'):'continue';
  if(!change&&type===lastType&&offsets[i]-last<12)continue;
  let instruction=type==='reverse'?'Sharp reversal in mapped path — check permitted movement':type==='continue'?'Continue on mapped path':'Mapped path bends '+type;
  if(change)instruction+=' towards '+String(r.labels[i]).slice(0,100);
  if(steps.length>=498){truncated=true;break;}
  steps.push({point:p[i],pointIndex:i,instruction});last=offsets[i];lastType=type;
 }
 // A partial sequence must not masquerade as a complete instruction list.
 if(truncated)return [{point:p.at(-1),pointIndex:p.length-1,instruction:'Mapped path ends — maneuver list unavailable for this complex route; review the full map and confirm actual destination access'}];
 steps.push({point:p.at(-1),pointIndex:p.length-1,instruction:'Mapped path ends — confirm actual destination access'});return steps;
}
return {bearing,cues};});
