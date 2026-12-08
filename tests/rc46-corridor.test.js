'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),R=require('../assets/regional-route'),V=require('../assets/regional-view'),H=require('../assets/regional-rehearsal'),A=require('../assets/offline-area');
const grid=Array.from({length:108},(_,i)=>({id:String(i),center:[101.5+(i%12)*.027,3+Math.floor(i/12)*.027],size:3000}));
test('diagonal corridor retains both endpoints and every intersecting padded section without exceeding memory section cap',()=>{
 const a=grid[0].center,b=grid.at(-1).center,s=R.selectSections(grid,a,b,V);assert.equal(s.corridor,'diagonal');assert(s.chunks.length<=64);assert(s.chunks.includes(grid[0]));assert(s.chunks.includes(grid.at(-1)));assert.deepEqual(R.selectSections(grid,b,a,V).chunks,s.chunks);
 const dx=s.paddingKm/(111.195*Math.cos(b[1]*Math.PI/180)),dy=s.paddingKm/111.195;
 for(let i=0;i<=500;i++){const t=i/500,p=a.map((x,k)=>x+(b[k]-x)*t);for(const c of grid.filter(c=>V.intersects(V.bounds(c),[p[0]-dx,p[1]-dy,p[0]+dx,p[1]+dy])))assert(s.chunks.includes(c));}
});
test('dense sub-three-metre mapped vertices no longer hide a right-angle bend',()=>{
 const points=[];for(let i=0;i<=30;i++)points.push([101.7+i*.00001,3.1]);for(let i=1;i<=30;i++)points.push([101.7003,3.1+i*.00001]);const r=H.plan({referenceOnly:true,points});assert.deepEqual(r.steps.map(s=>s.type),['start','left','end']);assert(Math.abs(r.steps[1].offset-r.total/2)<9);assert(H.bendPath(r.steps[1]));
});
test('dense straight geometry produces no invented bends',()=>{const points=Array.from({length:100},(_,i)=>[101.7+i*.00001,3.1]);assert.deepEqual(H.plan({referenceOnly:true,points}).steps.map(s=>s.type),['start','end']);});
