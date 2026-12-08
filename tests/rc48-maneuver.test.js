'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),R=require('../assets/regional-rehearsal'),C=require('../assets/offline-cues'),N=require('../assets/offline-nav'),L=require('../assets/lanes');
const a=[101.7,3.1],b=[101.701,3.1],c=[101.701,3.101],d=[101.7,3.101];
test('locally generated cues preserve exact later occurrences at a repeated route vertex',()=>{
 const points=[a,b,c,d,a,b,[101.702,3.1]],steps=C.cues({points}),saved=N.snapshot({mode:'drive',points,steps});
 const idx=L.index(points);assert(steps.some(s=>s.pointIndex===4));assert(saved.steps.some(s=>s.offset===Math.round(idx.offsets[4])));assert.equal(saved.steps.at(-1).offset,Math.round(idx.total));assert(N.valid(saved));
 // A forged or obsolete point index cannot move a marker to a different coordinate.
 const fallback=N.snapshot({mode:'drive',points,steps:[{point:b,pointIndex:3,instruction:'marker'}]});assert.equal(fallback.steps[0].offset,Math.round(idx.offsets[1]));
});
test('named-road transition near another bend is not suppressed in rehearsal or local cues',()=>{
 const points=[a,b,[101.701,3.10005],c],labels=['A','B','C'];
 const review=R.plan({referenceOnly:true,points,labels});assert(review.steps.some(s=>s.label==='C'));assert(C.cues({points,labels}).some(s=>s.instruction.includes('towards C')));assert(review.steps.every((s,i)=>i===0||s.offset>review.steps[i-1].offset));
});
test('dense bend picks stronger central vertex instead of the first threshold crossing',()=>{
 const points=[];for(let i=0;i<=30;i++)points.push([101.7+i*.00001,3.1]);for(let i=1;i<=30;i++)points.push([101.7003,3.1+i*.00001]);
 const r=R.plan({referenceOnly:true,points});assert.deepEqual(r.steps.map(s=>s.type),['start','left','end']);assert(Math.abs(r.steps[1].offset-r.total/2)<1);assert(Math.abs(r.steps[1].turn)>89);
});
test('complex local geometry does not present silently truncated maneuver sequence',()=>{
 const points=Array.from({length:1002},(_,i)=>[101.7+(i%2)*.001,3.1+i*.001]);const steps=C.cues({points});assert.equal(steps.length,1);assert.match(steps[0].instruction,/maneuver list unavailable/);assert.equal(steps[0].pointIndex,points.length-1);
});
