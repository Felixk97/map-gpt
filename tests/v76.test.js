const assert=require('node:assert/strict'),A=require('../assets/offline-area'),P=require('../assets/offline-replan');
const p=[101.699,3.1],q=[101.7,3.1],r=[101.701,3.1],now=Date.now();
const way=(id,tags)=>({type:'way',id,nodes:[1,2,3],tags,geometry:[p,q,r].map(([lon,lat])=>({lon,lat}))});
const rel={type:'relation',id:9,tags:{type:'restriction',restriction:'no_u_turn'},members:[{type:'way',ref:1,role:'from'},{type:'node',ref:2,role:'via'},{type:'way',ref:1,role:'to'}]};
const mk=elements=>A.normalize({elements},q,1000,'test');
assert.deepEqual(A.routeProfile(mk([way(1,{highway:'residential'}),rel]),p,r,'drive').points,[p,q,r]);
assert(A.routeProfile(mk([way(1,{highway:'trunk_link',oneway:'yes'})]),p,r,'drive'));
assert.throws(()=>A.routeProfile(mk([way(1,{highway:'trunk_link',oneway:'yes'})]),r,p,'drive'));
assert.throws(()=>A.routeProfile(mk([way(1,{highway:'trunk_link'})]),p,r,'drive'));
assert.throws(()=>A.routeProfile(mk([way(1,{highway:'motorway',oneway:'yes'})]),p,r,'drive'));
assert.throws(()=>A.routeProfile(mk([way(1,{highway:'footway','wheelchair:conditional':'no @ (Mo)'})]),p,r,'walk'));
const refs=P.roadReferences([mk([way(1,{highway:'primary',tunnel:'yes',layer:'-1'})])]);assert(P.tunnelNearby(refs,q,5));assert(!P.tunnelNearby(refs,q,50));
const a={time:now,speed:20,remaining:500,nextDistance:100};assert.deepEqual(P.tunnelEstimate(a,now+10000),{travel:75,remaining:425});assert.equal(P.tunnelEstimate(a,now+26000),null);assert.equal(P.tunnelEstimate({...a,nextDistance:20},now+2000),null);
assert(P.previewFresh({coord:q,time:now},{coord:q,time:now,accuracy:5},now));assert(!P.previewFresh({coord:q,time:now},{coord:r,time:now,accuracy:5},now));assert(!P.previewFresh({coord:q,time:now-61000},{coord:q,time:now,accuracy:5},now));assert(!P.previewFresh({coord:q,time:now},{coord:q,time:now-11000,accuracy:5},now));
console.log('V76 turn rules, conservative trunk links, tunnel estimates, preview freshness passed');

const N=require('../assets/offline-nav');let storage={v:null,getItem(){return this.v},setItem(k,v){this.v=v},removeItem(){this.v=null}};const route=N.snapshot({mode:'drive',from:'A',to:'B',target:r,points:[p,q,r],recoveryBlocked:true});const h=N.makeHandoff(route,{coord:q,time:now,accuracy:5},now);assert.equal(h.mode,'drive');assert(h.review);assert.deepEqual(h.to,r);storage.setItem(N.HANDOFF,JSON.stringify(h));assert.deepEqual(N.readHandoff(storage,now),h);assert.equal(N.readHandoff(storage,now),null);storage.setItem(N.HANDOFF,JSON.stringify(h));assert.equal(N.readHandoff(storage,now+121000),null);assert.throws(()=>N.makeHandoff(route,{coord:q,time:now-11000,accuracy:5},now));console.log('V76 handoff one-use, freshness and restriction review passed');
