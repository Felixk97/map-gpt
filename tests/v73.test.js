const assert=require('node:assert/strict'),M=require('../assets/mobility-guide');
const a=[101.7,3.1],b=[101.701,3.1],c=[101.702,3.1],d=[101.703,3.1];const route={mode:'cycle',from:'A',to:'D',points:[a,b,c,d],steps:[{point:b,instruction:'Turn right'},{point:c,instruction:'Continue'}],minutes:4,provider:'test',target:d};const g=M.create(route);const now=Date.now(),f=(coord,time,accuracy=5)=>({coord,time,accuracy});let m=g.update(f(a,now),now);assert.equal(m.state,'matched');assert.equal(m.nextTwo.length,2);assert(m.minutes>3.9);assert.equal(g.update(f(a,now),now).state,'duplicate');const off=[101.7003,3.1008];assert.equal(g.update(f(off,now+4000),now+4000).canReplan,false);assert.equal(g.update(f(off,now+8000),now+8000).canReplan,false);assert.equal(g.update(f(off,now+12000),now+12000).canReplan,true);assert(g.getFix(now+12000));assert.equal(g.getFix(now+30000),null);assert.throws(()=>g.replace({...route,mode:'motorcycle'}));assert.throws(()=>g.replace({...route,target:c}));assert.equal(g.getRoute().mode,'cycle');g.lost();assert.equal(g.update(f(b,now+14000),now+14000).state,'recovering');assert.equal(g.update(f(b,now+15000),now+15000).state,'matched');g.replace({...route,points:[b,c,d]});assert.equal(g.update(f(b,now+16000),now+16000).state,'matched');assert.equal(g.update(f(b,now+17000,90),now+17000).state,'weak');assert.equal(g.getFix(now+17000),null);console.log('V73 same-profile guidance, next turns, sustained off-route, stale fixes and recovery passed');
for(const mode of ['cycle','motorcycle']){
 const guide=M.create({...route,mode}),shifted=now-3600000;
 const selected=guide.getRoute();
 assert.equal(guide.update(f(a,now),now).state,'matched');
 assert.equal(guide.update(f(a,shifted),shifted).state,'recovering','first new fix must discard old clock epoch');
 assert.equal(guide.getFix(shifted),null);
 assert.equal(guide.update(f(a,shifted+1500),shifted+1500).state,'matched');
 assert.equal(guide.update(f(a,now),shifted+1500).state,'weak','late prior-epoch fix must not restore stale guidance');
 assert.equal(guide.getRoute(),selected);
}
