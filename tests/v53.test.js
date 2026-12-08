const assert=require('node:assert/strict'),D=require('../assets/driving-assist'),N=require('../assets/navigation'),L=require('../assets/lanes');
const a=[101.7,3.1],b=[101.7,3.104],c=[101.7,3.108],idx=L.index([a,b,c]);const grid=D.build([[80,'Main',[a,b]],[60,'Main',[b,c]]]);
assert.equal(D.limitAt(grid,idx,100),80);assert.equal(D.limitAt(grid,idx,650),60);assert.equal(D.limitAt(grid,idx,idx.offsets[1]),null);assert.equal(D.limitAt(grid,idx,1),null);
assert.equal(D.limitAt(D.build([[80,'Main',[a,b]],[50,'Parallel',[[101.70006,3.1],[101.70006,3.104]]]]),idx,100),null);
assert.equal(D.limitAt(D.build([[50,'Cross',[[101.69,3.101],[101.71,3.101]]]]),idx,110),null);
assert.equal(D.limitAt(D.build([[80,'Main',[a,b]]]),idx,650),null);
let upcoming=D.upcoming(grid,idx,150,80); // exact boundary may be unmapped; a continuous unambiguous sample is needed
assert.equal(upcoming?.limit,60);assert(upcoming.distance>=280&&upcoming.distance<=350);
let state=null;let r=D.speedState(state,{limit:60,speed:72,accuracy:8},1000);assert(!r.warning);r=D.speedState(r.state,{limit:60,speed:72,accuracy:8},3000);assert(r.warning&&r.announce);r.state.spoken=true;assert(!D.speedState(r.state,{limit:60,speed:75,accuracy:8},5000).announce);assert.equal(D.speedState(r.state,{limit:60,speed:75,accuracy:30},6000).state,null);assert(!D.speedState(r.state,{limit:60,speed:60,accuracy:8},6000).warning);
const ev=[{offset:100,maneuver:true},{offset:105,maneuver:false},{offset:125,maneuver:true},{offset:600,maneuver:true},{offset:1800,maneuver:true}];assert.deepEqual(N.upcomingTurns(ev,0),[ev[2],ev[3]]);assert.deepEqual(N.upcomingTurns(ev,4),[]);assert.equal(D.rerouteDelay(0),30000);assert.equal(D.rerouteDelay(1),60000);assert.equal(D.rerouteDelay(5),120000);assert(D.junctionWindow(110)>D.junctionWindow(30));
assert(D.position(D.at(idx,200),idx,L,180,2,40,180).opposite);assert(!D.position(D.at(idx,200),idx,L,180,2,40,0).uncertain);assert(D.position(D.at(idx,750),idx,L,180,1,40,0).uncertain);
console.log('V53: conservative mapped speed matching, conflicting nearby limits, sustained warning, upcoming turns, heading and reroute cooldown passed');
