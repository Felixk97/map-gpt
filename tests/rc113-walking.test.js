'use strict';const test=require('node:test'),assert=require('node:assert/strict'),A=require('../assets/offline-area');
const p=[101.7,3.1],q=[101.7002,3.1],r=[101.7004,3.1],conflict=[101.7002,3.1001];
const way=(id,nodes,points,tags={})=>({type:'way',id,nodes,tags:{highway:'footway',...tags},geometry:points.map(([lon,lat])=>({lon,lat}))});
const area=(elements,id)=>A.normalize({elements},q,500,'section '+id,id);
test('contradictory node geometry in one section cannot be reintroduced by a second section',()=>{const bad=area([way(1,[1,2],[p,q]),way(2,[2,3],[conflict,r])],1),good=area([way(3,[1,2,3],[p,q,r])],2);const merged=A.regionGraph([bad,good],'walk',{});assert.equal(merged.nodes.has('2'),false);assert.throws(()=>A.routeProfile([bad,good],p,r,'walk',{regionalPreview:true}),/permitted path|No connected/);});
test('one-way pedestrian endpoint is rejected instead of inventing a return path',()=>{const a=area([way(1,[1,2,3],[p,q,r],{'oneway:foot':'yes'})],1);assert.deepEqual(A.routeWalk(a,p,r).points,[p,q,r]);assert.throws(()=>A.routeWalk(a,r,p),/no permitted path/);});
