/* Provider lane guidance; never infer a lane from turn direction. */
(function(root,factory){const x=factory();if(typeof module==='object'&&module.exports)module.exports=x;else root.LaneGuide=x})(typeof globalThis!=='undefined'?globalThis:this,()=>{
 const finite=p=>Array.isArray(p)&&p.length===2&&p.every(Number.isFinite);
 const norm=s=>String(s||'').toLowerCase().replaceAll('_',' ');
 const arrows={'straight':'↑','left':'←','right':'→','slight left':'↖','slight right':'↗','sharp left':'↰','sharp right':'↱','uturn':'↶','left u turn':'↶','right u turn':'↷','none':'?'};
 const arrow=s=>arrows[norm(s)]||'?';
 function meters(a,b){let x=(b[0]-a[0])*111320*Math.cos((a[1]+b[1])*Math.PI/360),y=(b[1]-a[1])*110574;return Math.hypot(x,y)}
 function index(coords){let offsets=[0];for(let i=1;i<coords.length;i++)offsets.push(offsets[i-1]+meters(coords[i-1],coords[i]));return {coords,offsets,total:offsets.at(-1)}}
 // Bounded, approach-oriented schematic. Keep exact corner vertices and never invent branches.
 function junctionPath(idx,offset){
  if(!idx||!Number.isFinite(offset)||offset<0||offset>idx.total+1||!Number.isFinite(idx.total)||idx.total<1)return null;
  const {coords,offsets,total}=idx,at=d=>{d=Math.max(0,Math.min(total,d));let lo=0,hi=offsets.length-1;while(lo+1<hi){let m=(lo+hi)>>1;if(offsets[m]<=d)lo=m;else hi=m;}let f=(d-offsets[lo])/(offsets[hi]-offsets[lo]||1);return coords[lo].map((v,k)=>v+(coords[hi][k]-v)*f);};
  offset=Math.min(total,offset);const start=Math.max(0,offset-90),end=Math.min(total,offset+110),center=at(offset),cos=Math.cos(center[1]*Math.PI/180),xy=p=>[(p[0]-center[0])*111320*cos,(p[1]-center[1])*110574];
  let v=xy(at(Math.max(start,offset-25))),dx=-v[0],dy=-v[1];if(Math.hypot(dx,dy)<1){v=xy(at(Math.min(end,offset+25)));[dx,dy]=v;}const length=Math.hypot(dx,dy);if(length<1)return null;
  const ds=[start,offset,end];for(let d=start+8;d<end;d+=8)ds.push(d);for(let i=1;i<offsets.length-1;i++)if(offsets[i]>start&&offsets[i]<end)ds.push(offsets[i]);ds.sort((a,b)=>a-b);
  // Bound output on dense geometry; keep the precise maneuver anchor even if decimating.
  const unique=[...new Set(ds)],stride=Math.max(1,Math.ceil(unique.length/220)),local=unique.filter((d,i)=>i%stride===0||d===offset||i===unique.length-1).map(d=>{const [x,y]=xy(at(d));return [(x*dy-y*dx)/length,-(x*dx+y*dy)/length];});
  const scale=Math.min(2,102/Math.max(1,...local.map(p=>Math.abs(p[0]))),65/Math.max(1,...local.map(p=>Math.abs(p[1]))));return {path:local.map(([x,y])=>[120+x*scale,83+y*scale]),anchor:[120,83]};
 }
 function locate(p,idx,min=0,max=Infinity){
  let best=null;const {coords,offsets}=idx;
  // Index offsets are monotonic. Delimit candidate segments without scanning the rest of the route.
  function boundary(d,strict=false){let lo=0,hi=offsets.length;while(lo<hi){const mid=lo+((hi-lo)>>>1),v=offsets[mid];if(v<d||(strict&&v===d))lo=mid+1;else hi=mid;}return lo;}
  const sorted=Number.isFinite(idx.total);
  const first=sorted&&min>0?Math.max(1,boundary(min)):1;
  const end=sorted&&max<Infinity?Math.min(coords.length,boundary(max,true)+1):coords.length;
  if(first>=end)return null;
  const scale=Math.cos(p[1]*Math.PI/180);
  for(let i=first;i<end;i++){
   const start=offsets[i-1],finish=offsets[i],a=coords[i-1],b=coords[i];
   if(finish<min||start>max)continue;
   const x=(b[0]-a[0])*scale,y=b[1]-a[1],span=finish-start,lo=span?Math.max(0,(min-start)/span):0,hi=span?Math.min(1,(max-start)/span):1;
   if(lo>hi)continue;
   let u=((p[0]-a[0])*scale*x+(p[1]-a[1])*y)/(x*x+y*y||1);u=Math.max(lo,Math.min(hi,u));
   const q=[a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u],d=meters(p,q),offset=start+u*span;
   if(offset<min-1e-7||offset>max+1e-7)continue;
   if(!best||d<best.distance)best={offset,distance:d,point:q};
  }
  return best;
 }
 function lanes(raw,source){if(!Array.isArray(raw)||!raw.length||raw.length>24)return [];const tt=source==='TomTom';const out=[];for(const l of raw){if(!l||typeof l!=='object')return [];const values=tt?l.directions:l.indications;if(!Array.isArray(values)||!values.length||values.some(v=>typeof v!=='string'||!norm(v).trim()))return [];const directions=values.map(norm);const follow=tt?norm(l.follow):l.valid===true&&directions.length===1?directions[0]:'';if(directions.some(d=>!Object.hasOwn(arrows,d)||d==='none')||(tt&&follow&&!directions.includes(follow)))return [];out.push({directions,follow,valid:tt?!!follow:l.valid===true});}return out;}
 function events(route){let coords=route.geometry?.coordinates;if(!coords?.length||!coords.every(finite))return [];let idx=index(coords),out=[],last=0;
 if(route.providerGuidance){let g=route.providerGuidance;for(let s of g.sections||[]){if(s.sectionType!=='LANES'||!Number.isInteger(s.startPointIndex)||!Number.isInteger(s.endPointIndex)||s.startPointIndex<0||s.endPointIndex<s.startPointIndex||!coords[s.endPointIndex])continue;let ls=lanes(s.lanes,'TomTom');if(!ls.some(l=>l.valid))continue;let ins=(g.instructions||[]).find(i=>Number.isInteger(i.pointIndex)&&i.pointIndex>=s.endPointIndex&&idx.offsets[i.pointIndex]-idx.offsets[s.endPointIndex]<=300);out.push({source:'TomTom',point:coords[s.startPointIndex],offset:idx.offsets[s.startPointIndex],end:idx.offsets[s.endPointIndex],lanes:ls,title:ins?.message||'Follow the indicated lanes',road:ins?.street||'',exit:ins?.exitNumber||''})}}
 else for(let leg of route.legs||[])for(let step of leg.steps||[])for(let [j,it] of (step.intersections||[]).entries()){if(!finite(it.location))continue;let ls=lanes(it.lanes,'OSRM');if(!ls.some(l=>l.valid))continue;let hit=locate(it.location,idx,Math.max(0,last-5));if(!hit||hit.distance>30)continue;last=hit.offset;let m=step.maneuver||{},title=j===0&&m.type!=='depart'&&m.type!=='arrive'?([m.type,m.modifier].filter(Boolean).join(' ')||'Follow the indicated lanes'):'Follow the indicated lanes';out.push({source:route.provider==='Mapbox'?'Mapbox':'OSRM',point:it.location,offset:hit.offset,end:hit.offset,lanes:ls,title,modifier:j===0?m.modifier||'':'',road:j===0?step.name||step.ref||'':'',exit:j===0?step.exits||'':''})}
 return out.sort((a,b)=>a.offset-b.offset).filter((x,i,a)=>!i||Math.abs(x.offset-a[i-1].offset)>2||JSON.stringify(x.lanes)!==JSON.stringify(a[i-1].lanes));}
 return {arrow,index,locate,events,meters,junctionPath};
});
