'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),T=require('../assets/transit-guide');
test('wrong-direction evidence expires rather than combining old and fresh observations',()=>{
 const s={phase:'ride',leg:{stopCoords:[[101,3],[101.01,3]],alternateBranches:[[{coord:[100.99,3]},{coord:[100.98,3]}]]}};
 const f=(x,t)=>({coord:[x,3],timestamp:t,accuracy:8});const a=T.wrongDirection(s,f(100.99,1000),null,1000);assert.equal(a.warn,false);assert.equal(T.wrongDirection(s,f(100.98,602000),a.state,602000).warn,false);assert.equal(T.wrongDirection(s,f(100.98,12000),a.state,12000).warn,true);
});
test('invalid active journey index is not represented as a viable last-train connection',()=>{
 const j={legs:[{kind:'rail',from:'A',departure:1000,arrival:1500}]};for(const i of [-1,0.5,2])assert.equal(T.journeyRisk(j,500,i).state,'unknown');
});

test('malformed or directionally ambiguous branch records cannot trigger wrong-direction warnings',()=>{
 const leg={stopCoords:[[101,3]],alternateBranches:[null,[null,{coord:[100.99,3]},{coord:[100.98,3]}],[{coord:[100.98,3]},{coord:[100.99,3]}]]};const step={phase:'ride',leg};const f=(x,t)=>({coord:[x,3],accuracy:8,timestamp:t});const a=T.wrongDirection(step,f(100.99,1000),null,1000);assert.equal(a.warn,false);assert.equal(T.wrongDirection(step,f(100.98,13000),a.state,13000).warn,false);
});
test('wheelchair preference keeps normal alternatives selectable and favours fewer documented barriers',()=>{
 const A=require('../assets/access-journey');const leg={kind:'rail',from:'A',to:'B',route:'Test',boardingInfo:{vehicleWheelchair:'2'}};const fast={minutes:10,legs:[leg]},other={minutes:18,legs:[{...leg,boardingInfo:{vehicleWheelchair:'1'}}]};const options=[fast,other];assert.equal(A.preferredOption(options),1);assert.equal(options[0],fast);assert.equal(fast.walkProfile,undefined);
});

test('full-chain last departure includes a conservative same-platform change allowance in both planners',async()=>{
 const fs=require('node:fs'),vm=require('node:vm');const server=require('../netlify/functions/rail')._test;
 const ctx=vm.createContext({});vm.runInContext(fs.readFileSync(require.resolve('../assets/transit-core.js'),'utf8')+'\nthis.api={network,buildSchedule,plan};',ctx);
 const files={'stops.txt':'stop_id,stop_name,stop_lat,stop_lon\nA,A,3,101\nB,B,3,101.04\nC,C,3,101.08','routes.txt':'route_id,route_type,route_short_name\nR,1,First line\nS,1,Second line','trips.txt':'route_id,service_id,trip_id\nR,d,r1\nR,d,r2\nS,d,s1','stop_times.txt':'trip_id,arrival_time,departure_time,stop_id,stop_sequence\nr1,08:00:00,08:00:00,A,1\nr1,08:10:00,08:10:00,B,2\nr2,08:04:00,08:04:00,A,1\nr2,08:11:00,08:11:00,B,2\ns1,08:13:00,08:13:00,B,1\ns1,08:24:00,08:24:00,C,2','calendar.txt':'service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\nd,1,1,1,1,1,1,1,20260101,20261231'};
 for(const api of [server,ctx.api]){const g=api.network({rapid:files});api.buildSchedule(g,{rapid:files});const j=await api.plan(g,[101,3],[101.08,3],'rail','2026-12-06T07:55');assert.equal(j.boardings,2);assert.equal(j.lastChain.departure,Date.parse('2026-12-06T07:58:00Z')/1000);assert.equal(j.safeChain,null);}
});

test('platform labels strip display prefixes without changing real IDs or claiming placeholders',()=>{
 assert.deepEqual(T.expectedPlatform({boardingPlatform:'Platform:2'}),{label:'2',source:'published'});
 assert.deepEqual(T.expectedPlatform({boardingPlatform:'Platform kereta api 2 B'}),{label:'2 B',source:'published'});
 assert.deepEqual(T.expectedPlatform({boardingPlatform:'Bay-2A'}),{label:'2A',source:'published'});
 assert.deepEqual(T.expectedPlatform({boardingPlatform:'Bayview'}),{label:'BAYVIEW',source:'published'});
 assert.equal(T.expectedPlatform({boardingPlatform:'Platform N/A'}),null);
 assert.equal(T.expectedPlatform({boardingPlatform:'Platform:'}),null);
 assert.equal(T.platformCheck({boardingPlatform:'Platform #2A'},'Landasan：2A'),'match');
 assert.equal(T.platformCheck({boardingPlatform:'Platform #2A'},'Bay-2B'),'different');
 const ref={kind:'rail',route:'MRT Kajang Line',direction:'Kwasa Damansara',from:'Tun Razak Exchange'};
 assert.equal(T.platformContext({...ref,boardingPlatform:'Platform:2'}).conflict,false);
 assert.equal(T.platformContext({...ref,boardingPlatform:'Platform #1'}).conflict,true);
 assert.equal(T.platformContext({...ref,boardingPlatform:'Unknown'}).conflict,false);
});
