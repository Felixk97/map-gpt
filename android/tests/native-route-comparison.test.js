'use strict';
const test=require('node:test'),assert=require('node:assert/strict');
const A=require('../../assets/offline-area'),R=require('../../assets/regional-route'),N=require('../workspace/native-graph-adapter'),C=require('../workspace/native-route-comparison');
test('comparison preparation uses same normalized road graph and excludes unsupported large input',()=>{
 const coords=[[101.7,3.1],[101.701,3.1],[101.702,3.1]],area=A.normalize({elements:[{type:'way',id:1,nodes:[1,2,3],tags:{highway:'residential'},geometry:coords.map(([lon,lat])=>({lon,lat}))}]},coords[1],1000,'Test',1),r=R.plan([area],coords[0],coords[2],{}),c=N.comparison([area],coords[0],coords[2],{},r);
 assert.ok(c.payload);assert.equal(c.distance,r.distance);assert.deepEqual(c.expected,[0,1,2]);assert.equal(N.comparison([{features:[{points:new Array(20001)}]}],coords[0],coords[2],{},r),null);
});
test('native comparison distinguishes matching path, differing path, distance and errors',()=>{
 const ref={distance:30,expected:[0,1,2]};assert.match(C.classify('found 30.0 0 1 2',ref),/^Same/);assert.match(C.classify('found 30.0 0 3 2',ref),/^Distance agrees/);assert.match(C.classify('found 31.0 0 1 2',ref),/^Different/);assert.match(C.classify('no-path',ref),/unavailable/);assert.match(C.classify('found NaN 0 1 2',ref),/^Different/);
});
test('message channel ignores stale replies and cancellation, falls back when missing',()=>{
 const sent=[],notes=[],port={postMessage:s=>sent.push(s),close(){},start(){}};const ref={payload:'graph',distance:30,expected:[0,1,2]};C.compare(ref,s=>notes.push(s));assert.match(notes.pop(),/unavailable/);C.connect(port);C.compare(ref,s=>notes.push(s));const old=sent.at(-1).split('\n')[0];C.cancel();C.compare(ref,s=>notes.push(s));const now=sent.at(-1).split('\n')[0];port.onmessage({data:old+'\nfound 30 0 1 2'});assert.equal(notes.length,0);port.onmessage({data:now+'\nfound 30 0 1 2'});assert.match(notes.pop(),/^Same/);C.compare(ref,s=>notes.push(s));const cancelled=sent.at(-1).split('\n')[0];C.cancel();assert.equal(sent.at(-1),'cancel\n'+cancelled);port.onmessage({data:cancelled+'\nfound 30 0 1 2'});assert.equal(notes.length,0);
});

test('replacement ports ignore old replies and cancel outstanding jobs',()=>{
 const a=[],b=[],notes=[],p={postMessage:s=>a.push(s),close(){},start(){}},q={postMessage:s=>b.push(s),close(){},start(){}};const ref={payload:'graph',distance:30,expected:[0,1,2]};C.connect(p);C.compare(ref,s=>notes.push(s));const old=a.at(-1).split('\n')[0];C.connect(q);assert.equal(a.at(-1),'cancel\n'+old);C.compare(ref,s=>notes.push(s));const id=b.at(-1).split('\n')[0];p.onmessage({data:id+'\nfound 30 0 1 2'});assert.equal(notes.length,0);q.onmessage({data:id+'\nfound 30 0 1 2'});assert.match(notes.pop(),/^Same/);
});
test('malformed result cannot be classified as a matching path',()=>{
 const r={distance:0,expected:[0]};assert.doesNotMatch(C.classify('found  ',r),/^Same/);assert.doesNotMatch(C.classify('found 0 ',r),/^Same/);assert.doesNotMatch(C.classify('found 0 0e0',r),/^Same/);
});
