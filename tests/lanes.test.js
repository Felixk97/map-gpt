const assert=require('node:assert/strict'), L=require('../assets/lanes');
const points=[[101.7,3.1],[101.701,3.1],[101.702,3.1],[101.703,3.1]];
let r={geometry:{coordinates:points},legs:[{steps:[{name:'Example highway',maneuver:{type:'off ramp',modifier:'left'},intersections:[{location:points[1],lanes:[{indications:['left'],valid:true},{indications:['straight'],valid:false},{indications:['straight','right'],valid:false}]},{location:points[2]}]}]}]};
let e=L.events(r);assert.equal(e.length,1);assert.equal(e[0].lanes.length,3);assert.equal(e[0].lanes[0].valid,true);assert.equal(e[0].lanes[1].valid,false);assert.equal(e[0].source,'OSRM');assert(e[0].offset>100&&e[0].offset<120);assert.equal(L.arrow('SLIGHT_RIGHT'),'↗');assert.equal(L.events({geometry:r.geometry}).length,0);
let tt={geometry:r.geometry,providerGuidance:{sections:[{sectionType:'LANES',startPointIndex:1,endPointIndex:2,lanes:[{directions:['STRAIGHT']},{directions:['SLIGHT_RIGHT'],follow:'SLIGHT_RIGHT'}]}],instructions:[{pointIndex:2,message:'Keep right',street:'Example road',exitNumber:'10'}]}};let t=L.events(tt);assert.equal(t.length,1);assert.equal(t[0].lanes[1].follow,'slight right');assert.equal(t[0].lanes[0].valid,false);assert.equal(t[0].exit,'10');assert(t[0].end>t[0].offset);assert.equal(L.events({...tt,providerGuidance:{sections:[{sectionType:'LANES',startPointIndex:8,endPointIndex:10,lanes:[]}]}}).length,0);
assert(L.locate([101.701,3.102],L.index(points)).distance>200);assert.equal(L.events({...r,legs:[{steps:[{intersections:[{location:points[1],lanes:[{indications:['straight'],valid:false}]}]}]}]}).length,0);
console.log('Lane tests passed: OSRM, TomTom, missing data, invalid indices, distance and off-route detection.');

const {test:boundedLocateTest}=require('node:test');
boundedLocateTest('bounded lane matching agrees with linear matching on loops, exact boundaries and repeated points',()=>{
 const lanes=require('../assets/lanes'),assert=require('node:assert/strict');
 const prior=function locate(p,idx,min=0,max=Infinity){let best=null;const {coords,offsets}=idx;for(let i=1;i<coords.length;i++){if(offsets[i]<min||offsets[i-1]>max)continue;let a=coords[i-1],b=coords[i],scale=Math.cos(p[1]*Math.PI/180),x=(b[0]-a[0])*scale,y=b[1]-a[1],u=((p[0]-a[0])*scale*x+(p[1]-a[1])*y)/(x*x+y*y||1);let span=offsets[i]-offsets[i-1],lo=span?Math.max(0,(min-offsets[i-1])/span):0,hi=span?Math.min(1,(max-offsets[i-1])/span):1;if(lo>hi)continue;u=Math.max(lo,Math.min(hi,u));let q=[a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u],d=meters(p,q),offset=offsets[i-1]+u*(offsets[i]-offsets[i-1]);if(offset<min-1e-7||offset>max+1e-7)continue;if(!best||d<best.distance)best={offset,distance:d,point:q}}return best};
 for(const count of [8,65,661]){
  const coords=Array.from({length:count},(_,i)=>[101.7+Math.sin(i*.123)*.009,3.1+Math.sin(i*.211)*.009]);
  coords[3]=coords[2];coords[4]=coords[2];
  const idx=lanes.index(coords);
  for(let i=0;i<count;i+=Math.max(1,Math.floor(count/25))){
   const p=[coords[i][0]+.000061,coords[i][1]-.00004],d=idx.offsets[i];
   for(const [min,max] of [[0,Infinity],[d,d],[Math.max(0,d-130),d+270],[d+100,d+500],[d+100,d-75],[-Infinity,d],[-20,-1],[idx.total+1,Infinity]]){
    assert.deepEqual(lanes.locate(p,idx,min,max),prior(p,idx,min,max));
   }
  }
 }
 function meters(a,b){return lanes.meters(a,b);}
});
