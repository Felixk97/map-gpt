/* Approximate road surfaces, not a surveyed HD map. Geometry is in metres locally. */
(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.RoadGeometry=api})(globalThis,()=>{
 const rad=Math.PI/180,valid=p=>Array.isArray(p)&&p.length>=2&&p.slice(0,2).every(Number.isFinite);
 const fc=features=>({type:'FeatureCollection',features});
 const num=(v,max)=>{if(!/^\d+(?:\.\d+)?(?:\s*m)?$/.test(String(v??'').trim()))return null;let n=parseFloat(v);return n>0&&n<=max?n:null};
 function clean(coords){return (coords||[]).filter(valid).filter((p,i,a)=>!i||p[0]!==a[i-1][0]||p[1]!==a[i-1][1]);}
 function offset(coords,d){let a=clean(coords);if(a.length<2)return [];let k=111320*Math.cos(a[0][1]*rad),m=110574;if(Math.abs(k)<1)return [];let p=a.map(c=>[(c[0]-a[0][0])*k,(c[1]-a[0][1])*m]);let normals=p.slice(1).map((q,i)=>{let x=q[0]-p[i][0],y=q[1]-p[i][1],n=Math.hypot(x,y)||1;return [-y/n,x/n]});return p.map((q,i)=>{let u=normals[Math.max(0,i-1)],v=normals[Math.min(normals.length-1,i)];let x=u[0]+v[0],y=u[1]+v[1],len=Math.hypot(x,y);if(len<.01){x=v[0];y=v[1];len=1}x/=len;y/=len;let s=d/Math.max(.5,x*v[0]+y*v[1]);return [a[0][0]+(q[0]+x*s)/k,a[0][1]+(q[1]+y*s)/m]});}
 function ribbon(coords,width){let a=offset(coords,width/2),b=offset(coords,-width/2);if(a.length<2)return null;let ring=[...a,...b.reverse(),a[0]];return {type:'Polygon',coordinates:[ring]};}
 function attributes(t={}){let n=num(t.lanes,12);n=Number.isInteger(n)?n:null;let explicit=num(t.width,60);let width=explicit??(n?n*3.25:({motorway:10,trunk:9,primary:8,secondary:7,tertiary:6,motorway_link:5,trunk_link:5}[t.highway]||5.5));let bridge=!!t.bridge&&t.bridge!=='no',tunnel=!!t.tunnel&&t.tunnel!=='no';let level=Number(t.layer);let raised=bridge&&!tunnel;return {lanes:n,width,widthSource:explicit?'OSM width':n?'estimated from mapped lane count':'estimated from road class',raised,tunnel,level:Number.isFinite(level)?level:null,highway:t.highway||'',name:t.name||'',destination:t.destination||'',ref:t.ref||''};}
 function feature(geometry,properties){return {type:'Feature',geometry,properties};}
 function build(elements){let surfaces=[],markings=[],bridges=[],bridgeMarks=[],lanes=0;for(let e of (elements||[]).slice(0,700)){if(e.type!=='way'||!e.tags?.highway||!Array.isArray(e.geometry))continue;let a=attributes(e.tags);if(a.tunnel)continue;let coords=clean(e.geometry.map(p=>[p.lon,p.lat]));if(coords.length<2||coords.length>2500)continue;let geom=ribbon(coords,a.width);if(!geom)continue;let height=a.raised?Math.max(1,Math.min(4,a.level??1))*4.5:0;let p={name:a.name,width:a.width,widthSource:a.widthSource,lanes:a.lanes??0,height,base:Math.max(0,height-.7),highway:a.highway};(a.raised?bridges:surfaces).push(feature(geom,p));if(a.lanes&&a.lanes>1){lanes++;for(let i=1;i<a.lanes;i++){let line=offset(coords,(i/a.lanes-.5)*a.width);if(line.length<2)continue;if(a.raised){/* raised markings use a narrow ribbon; no inferred marking pattern */let g=ribbon(line,.13);if(g)bridgeMarks.push(feature(g,{height:height+.035,base:height}));}else markings.push(feature({type:'LineString',coordinates:line},{kind:'schematic divider'}));}}}return {surfaces:fc(surfaces),markings:fc(markings),bridges:fc(bridges),bridgeMarks:fc(bridgeMarks),lanes};}
 // LaneGuide.index provides sorted cumulative distances; look up just the visible route window.
 function localRoute(idx,along,before=220,after=1000){
  if(!idx?.coords?.length||idx.coords.length<2)return [];
  const {coords,offsets,total}=idx,a=Math.max(0,along-before),b=Math.min(total,along+after);
  function boundary(d,strict=false){let lo=0,hi=offsets.length;while(lo<hi){const mid=lo+((hi-lo)>>>1),v=offsets[mid];if(v<d||(strict&&v===d))lo=mid+1;else hi=mid;}return lo;}
  function at(d,i){if(i<=0||i>=coords.length)return coords[0];const t=(d-offsets[i-1])/(offsets[i]-offsets[i-1]||1);return coords[i-1].map((v,j)=>v+(coords[i][j]-v)*t);}
  const end=boundary(b);
  return clean([at(a,boundary(a)),...coords.slice(boundary(a,true),end),at(b,end)]);
 }
 function trafficFeatures(history){return fc((history?.segments||[]).filter(s=>Number.isFinite(s.ratio)&&s.coordinates?.length===2&&s.coordinates.every(valid)).map(s=>feature({type:'LineString',coordinates:s.coordinates},{ratio:s.ratio,color:s.ratio<1.25?'#19b88c':s.ratio<1.75?'#e9a52d':'#e25555'})));}
 // Road-cache entries only need a direction, an anchor and short labels, not the raw ways.
 function signCandidates(elements){
  const out=[];
  for(const e of elements||[]){
   if(e?.type!=='way'||!Array.isArray(e.geometry))continue;
   const t=e.tags||{},reverse=t.oneway==='-1';
   const forward=t.oneway==='yes'||t.oneway==='1'||t.highway==='motorway'&&!t.oneway;
   if(!forward&&!reverse)continue;
   const text=String(t[reverse?'destination:backward':'destination:forward']||t.destination||'').trim().slice(0,160);
   const ref=String(t[reverse?'destination:ref:backward':'destination:ref:forward']||t['destination:ref']||'').trim().slice(0,80);
   if(!text&&!ref)continue;
   const g=e.geometry,step=reverse?-1:1;
   let a=null;
   for(let i=reverse?g.length-1:0;i>=0&&i<g.length;i+=step){
    const p=g[i];if(!Number.isFinite(p?.lon)||!Number.isFinite(p?.lat))continue;
    if(!a){a=[p.lon,p.lat];continue;}
    if(a[0]===p.lon&&a[1]===p.lat)continue;
    out.push({a,b:[p.lon,p.lat],text,ref});break;
   }
  }
  return out;
 }
 function matchSignCandidates(candidates,idx,L,along=0){
  if(!idx?.coords?.length)return [];
  const out=[],dir=(a,b)=>Math.atan2((b[0]-a[0])*Math.cos(a[1]*rad),b[1]-a[1])/rad;
  const angle=(a,b)=>Math.abs(((a-b+540)%360)-180);
  for(const {a,b,text,ref} of candidates||[]){
   const len=L.meters(a,b);if(len<2)continue;
   const f=Math.min(1,20/len),q=a.map((v,j)=>v+(b[j]-v)*f);
   const h1=L.locate(a,idx,Math.max(0,along-60),along+1200),h2=L.locate(q,idx,Math.max(0,along-60),along+1200);
   if(!h1||!h2||h1.distance>12||h2.distance>12||h2.offset-h1.offset<Math.min(4,len*.4)||angle(dir(a,q),dir(h1.point,h2.point))>25)continue;
   out.push({offset:h1.offset,text,ref});
  }
  return out.sort((a,b)=>a.offset-b.offset);
 }
 function mappedSigns(elements,idx,L,along=0){return matchSignCandidates(signCandidates(elements),idx,L,along);}
 return {fc,clean,offset,ribbon,attributes,build,localRoute,trafficFeatures,mappedSigns,signCandidates,matchSignCandidates};
});
