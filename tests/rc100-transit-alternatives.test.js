'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm');
const server=require('../netlify/functions/rail')._test;
const ctx=vm.createContext({});vm.runInContext(fs.readFileSync(require.resolve('../assets/transit-core.js'),'utf8')+'\nthis.api={network,buildSchedule,plan,planOptions};',ctx);const browser=ctx.api;
// Synthetic interchange network, NOT actual Malaysian station data or operating times.
const files={'stops.txt':'stop_id,stop_name,stop_lat,stop_lon\nA,Origin Station,3,101\nB,Interchange One,3,101.04\nC,Interchange Two,3,101.08\nD,Destination Station,3,101.12',
'routes.txt':'route_id,route_type,route_short_name\nA,1,Ampang Test\nK,1,Kajang Test\nJ,1,Kelana Test\nB,3,Bus Test',
 'trips.txt':'route_id,service_id,trip_id\nA,d,a\nK,d,k\nJ,d,j\nJ,d,j2\nB,d,b',
 'stop_times.txt':'trip_id,arrival_time,departure_time,stop_id,stop_sequence\na,08:00:00,08:00:00,A,1\na,08:10:00,08:10:00,B,2\nk,08:02:00,08:02:00,A,1\nk,08:14:00,08:14:00,C,2\nj,08:15:00,08:15:00,B,1\nj,08:20:00,08:20:00,C,2\nj,08:25:00,08:25:00,D,3\nj2,08:22:00,08:22:00,C,1\nj2,08:30:00,08:30:00,D,2\nb,08:05:00,08:05:00,A,1\nb,08:50:00,08:50:00,D,2',
 'calendar.txt':'service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date\nd,1,1,1,1,1,1,1,20260101,20261231'};
const o=[101,3],d=[101.12,3],date='2026-12-06T07:55';const routes=j=>Array.from(j.legs.filter(l=>l.route),l=>l.route).join(' + ');
function graph(api){const g=api.network({rapid:files});api.buildSchedule(g,{rapid:files});return g;}
for(const [name,api] of [['server',server],['browser',browser]]){
 test(name+' finds distinct rail combinations sharing the final line, keeps bus option and sorts by duration',async()=>{const r=await api.planOptions(graph(api),o,d,date);const rail=r.options.filter(x=>x.option==='rail');assert(rail.some(j=>routes(j)==='Ampang Test + Kelana Test'));assert(rail.some(j=>routes(j)==='Kajang Test + Kelana Test'));assert(r.options.some(j=>j.option==='bus'));assert(r.options.every((j,i)=>i===0||j.minutes>=r.options[i-1].minutes));assert(r.alternativeSearch.attempted<=5);});
 test(name+' respects existing exclusions and deduplicates alternatives',async()=>{const r=await api.planOptions(graph(api),o,d,date,['Ampang Test']);assert(r.options.every(j=>!routes(j).includes('Ampang Test')));assert(r.options.some(j=>routes(j)==='Kajang Test + Kelana Test'));const signatures=r.options.map(j=>JSON.stringify([j.option,...j.legs.filter(l=>l.route).map(l=>[l.route,l.from,l.to])]));assert.equal(new Set(signatures).size,signatures.length);});
 test(name+' preserves base journeys when extra search budget is zero, no fabricated late service',async()=>{const g=graph(api),r=await api.planOptions(g,o,d,date,[],()=>{},0);assert(r.alternativeSearch.limited);assert.equal(r.alternativeSearch.attempted,0);assert.equal(r.options.filter(j=>j.option==='rail').length,1);const late=await api.planOptions(g,o,d,'2026-12-06T22:00');assert.equal(late.options.length,0);});
 test(name+' optional deadline rejects expired alternative search',async()=>{await assert.rejects(api.plan(graph(api),o,d,'rail',date,undefined,[],Date.now()-1),e=>e.code==='ALTERNATIVE_BUDGET');});
}
