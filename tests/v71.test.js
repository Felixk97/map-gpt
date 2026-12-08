const assert=require('node:assert/strict'),A=require('../assets/offline-area'),C=require('../assets/offline-cues'),N=require('../assets/offline-nav'),fs=require('node:fs');
const p=[101.697,3.1],q=[101.7,3.1],r=[101.703,3.1],t=[101.703,3.102];
const way=(id,nodes,points,tags={highway:'footway'})=>({type:'way',id,nodes,tags,geometry:points.map(([lon,lat])=>({lon,lat}))});
const a=A.normalize({elements:[way(1,[1,2],[p,q])]},[101.6985,3.1],500,'west',1),b=A.normalize({elements:[way(2,[2,3,4],[q,r,t])]},[101.7015,3.101],500,'east',2);
const route=A.routeProfile([a,b],p,t);assert.deepEqual(route.points,[p,q,r,t]);assert(C.cues(route).some(s=>s.instruction.includes('left')));assert(C.cues(route).at(-1).instruction.includes('confirm actual'));
const disconnected=A.normalize({elements:[way(2,[22,3,4],[q,r,t])]},[101.7015,3.101],500,'east',2);assert.throws(()=>A.routeProfile([a,disconnected],p,t),/No connected/);
const blocked=A.normalize({elements:[way(2,[2,3,4],[q,r,t]),{type:'node',id:2,lon:q[0],lat:q[1],tags:{barrier:'gate'}}]},[101.7015,3.101],500,'east',2);assert.throws(()=>A.routeProfile([a,blocked],p,t));
const denied=A.normalize({elements:[way(1,[1,2],[p,q],{highway:'footway',foot:'no'}),way(2,[2,3,4],[q,r,t])]},[101.7,3.1],1000,'updated',3);assert.throws(()=>A.routeProfile([a,b,denied],p,t));
for(const mode of ['cycle','motorcycle']){const snap=N.snapshot({mode,points:route.points,steps:C.cues(route),target:t});assert(N.valid(snap));assert(snap.steps.length>=2);}
for(const f of ['offline-worker.js','assets/offline-init.js']){const s=fs.readFileSync(require('node:path').join(__dirname,'..',f),'utf8');assert(s.includes(require('../RELEASE_VERSION.json').offlineCache));assert(s.includes('assets/offline-cues.js'));}console.log('V71 cross-region connectivity, blocked nodes, conflicting access, route cues and cache checks passed');
