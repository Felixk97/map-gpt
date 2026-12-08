const {test}=require('node:test'),assert=require('node:assert/strict');
const H=require('../workspace/android-map-home');
test('connection loss never reloads existing map or route',()=>{
 assert.deepEqual(H.transition(true,false,{ready:true,active:true}),{changed:true,reload:false});
 assert.equal(H.transition(false,true,{ready:true,active:true}).reload,false);
 assert.equal(H.transition(false,true,{failed:true,route:true}).reload,false);
 assert.equal(H.transition(false,true,{failed:true,active:true}).reload,false);
 assert.equal(H.transition(false,true,{failed:true}).reload,true);
 assert.equal(H.transition(true,true,{failed:true}).changed,false);
});
test('GPS only accepts recent accurate coordinates',()=>{
 const p={timestamp:10000,coords:{latitude:3.1,longitude:101.7,accuracy:15}};
 assert.deepEqual(H.fix(p,10001),{coord:[101.7,3.1],accuracy:15,time:10000});
 assert.equal(H.fix(p,26000),null);assert.equal(H.fix(p,7000),null);
 assert.equal(H.fix({...p,coords:{...p.coords,accuracy:100}},10001),null);
 assert.equal(H.fix({...p,coords:{...p.coords,latitude:99}},10001),null);
});
