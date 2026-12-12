const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),G=require('../assets/road-geometry'),L=require('../assets/lanes');
(async()=>{let calls=[],nodes={},layers=new Map(),sources=new Map();for(let k of ['drive-selected-shadow','drive-selected-line','drive-selected-outline','drive-alt-line','drive-alt-outline'])layers.set(k,{});const map={getSource:id=>sources.get(id),getLayer:id=>layers.get(id),addSource(id,v){sources.set(id,{data:v.data,setData(x){this.data=x}})},addLayer(v){layers.set(v.id,v)},setLayoutProperty(id,k,v){layers.get(id)[k]=v},setPaintProperty(id,k,v){layers.get(id)[k]=v},getPitch:()=>0,getZoom:()=>15,easeTo:o=>calls.push(o)};const window={RoadGeometry:G};let requests=0;let context={window,map,LaneGuide:L,console,AbortController,URLSearchParams,setTimeout,clearTimeout,document:{getElementById:id=>nodes[id]??=( {textContent:'',hidden:true,setAttribute(k,v){this[k]=v}} ),querySelector:()=>({clientHeight:800})},fetch:async()=>{requests++;throw Error('Offline fixture')}};vm.createContext(context);vm.runInContext(fs.readFileSync(require.resolve('../assets/road-view'),'utf8'),context);let R=window.RoadView;assert.equal(R.enabled,false);assert.equal(requests,0);let route={geometry:{coordinates:[[101.7,3.1],[101.701,3.101],[101.702,3.102]]}};assert(R.enable(route,route.geometry.coordinates[0]));await new Promise(r=>setImmediate(r));assert.equal(R.enabled,true);assert.equal(requests,1);assert.match(nodes.roadViewStatus.textContent,/Route-only approximation/);assert.equal(calls[0].pitch,60);assert.equal(layers.get('drive-selected-line')['line-color'],'#3886ff');assert.equal(layers.get('drive-alt-line').visibility,'none');assert.equal(sources.get('v22-road-fallback').data.features.length,1);assert(!layers.has('my-3d-buildings'));R.disable();assert.equal(R.enabled,false);assert.equal(calls.at(-1).pitch,0);assert.equal(layers.get('drive-alt-line').visibility,'visible');assert.equal(sources.get('v22-road-fallback').data.features.length,0);assert(nodes.roadViewStatus.hidden);console.log('V22: independent road toggle, offline fallback, restoration and no building changes passed');})().catch(e=>{console.error(e);process.exitCode=1});

const {test}=require('node:test');
test('3D ribbon clipping preserves exact vertices and reads only nearby offsets on a long route',()=>{
 const old=(idx,along,before=220,after=1000)=>{let a=Math.max(0,along-before),b=Math.min(idx.total,along+after);function at(d){let i=idx.offsets.findIndex(v=>v>=d);if(i<=0)return idx.coords[0];let t=(d-idx.offsets[i-1])/(idx.offsets[i]-idx.offsets[i-1]||1);return idx.coords[i-1].map((v,j)=>v+(idx.coords[i][j]-v)*t);}return G.clean([at(a),...idx.coords.filter((_,i)=>idx.offsets[i]>a&&idx.offsets[i]<b),at(b)]);};
 const coords=Array.from({length:60000},(_,i)=>[101.7+i*.00009,3.1+(i%17)*.00002]);coords[12345]=coords[12344];coords[12346]=coords[12344];
 const idx=L.index(coords);
 for(const position of [0,15,idx.offsets[12344],idx.offsets[35010]+0.123,idx.total-12,idx.total])assert.deepEqual(G.localRoute(idx,position),old(idx,position));
 const expected=old(idx,idx.offsets[35010]);let reads=0;
 const tracked={...idx,offsets:new Proxy(idx.offsets,{get(target,key,receiver){if(typeof key==='string'&&/^\d+$/.test(key))reads++;return Reflect.get(target,key,receiver);}})};
 assert.deepEqual(G.localRoute(tracked,idx.offsets[35010]),expected);
 assert.ok(reads<100,`too many offset reads: ${reads}`);
});

test('3D cached sign candidates are compact and preserve directional and near-route matching',()=>{
 const {clean}=G,rad=Math.PI/180;
 const prior=function mappedSigns(elements,idx,L,along=0){if(!idx?.coords?.length)return [];let out=[];const dir=(a,b)=>Math.atan2((b[0]-a[0])*Math.cos(a[1]*rad),b[1]-a[1])/rad;const angle=(a,b)=>Math.abs(((a-b+540)%360)-180);for(let e of elements||[]){let t=e.tags||{};if(e.type!=='way'||!e.geometry?.length)continue;let forward=t.oneway==='yes'||t.oneway==='1'||t.highway==='motorway'&&!t.oneway,reverse=t.oneway==='-1';if(!forward&&!reverse)continue;let text=String(t[reverse?'destination:backward':'destination:forward']||t.destination||'').trim(),ref=String(t[reverse?'destination:ref:backward':'destination:ref:forward']||t['destination:ref']||'').trim();if(!text&&!ref)continue;let c=clean(e.geometry.map(q=>[q.lon,q.lat]));if(reverse)c.reverse();if(c.length<2)continue;let a=c[0],b=c[1],len=L.meters(a,b);if(len<2)continue;let f=Math.min(1,20/len),q=a.map((v,j)=>v+(b[j]-v)*f);let h1=L.locate(a,idx,Math.max(0,along-60),along+1200),h2=L.locate(q,idx,Math.max(0,along-60),along+1200);if(!h1||!h2||h1.distance>12||h2.distance>12||h2.offset-h1.offset<Math.min(4,len*.4)||angle(dir(a,q),dir(h1.point,h2.point))>25)continue;out.push({offset:h1.offset,text:text.slice(0,160),ref:ref.slice(0,80)});}return out.sort((a,b)=>a.offset-b.offset);};

 const coords=Array.from({length:2500},(_,i)=>({lon:101.7,lat:3.1+i*.000045}));
 const reversed=[...coords].reverse();
 const elements=[
  {type:'way',tags:{highway:'primary',oneway:'yes','destination:forward':'  '+('North '.repeat(50)),'destination:ref:forward':'  RT 1  ',description:'x'.repeat(5000)},geometry:[coords[0],{lon:null,lat:null},coords[0],...coords]},
  {type:'way',tags:{highway:'residential',oneway:'-1','destination:backward':'Reverse north','destination:ref:backward':'Y7'},geometry:[...reversed,reversed.at(-1)]},
  {type:'way',tags:{highway:'motorway',destination:'Motorway'},geometry:coords},
  {type:'way',tags:{highway:'service',destination:'No direction'},geometry:coords},
  {type:'way',tags:{highway:'primary',oneway:'yes',destination:'Nearby parallel'},geometry:coords.map(({lon,lat})=>({lon:lon+.0003,lat}))}
 ];
 const candidates=G.signCandidates(elements);assert.equal(candidates.length,4);
 assert.ok(JSON.stringify(candidates).length<850);
 assert.ok(candidates.every(x=>Object.keys(x).join(',')==='a,b,text,ref'));
 assert.ok(prior(elements,L.index([[101.7,3.1],[101.7,3.109]]),L,0).length>=2);
 for(const geometry of [[[101.7,3.1],[101.7,3.109]],[[101.7,3.109],[101.7,3.1]],[[101.7,3.1],[101.7,3.108],[101.7,3.1]],[[101.7003,3.1],[101.7003,3.109]]]){
  const idx=L.index(geometry);
  for(const along of [0,20,500,900])assert.deepEqual(G.matchSignCandidates(candidates,idx,L,along),prior(elements,idx,L,along));
 }
 let reads=0;const measured=new Proxy(coords,{get(a,k,r){if(typeof k==='string'&&/^[0-9]+$/.test(k))reads++;return Reflect.get(a,k,r);}});
 assert.equal(G.signCandidates([{type:'way',tags:{oneway:'yes',destination:'North'},geometry:measured}]).length,1);
 assert.equal(reads,2);
});

test('road context expires, refreshes changed one-way signs, and never fetches while offline',async()=>{
 let now=1000000,requests=0,oneway='yes',offline=false,fail=false,seq=0;
 const timers=new Map(),handlers={},nodes={},layers=new Map(),sources=new Map();
 const tick=async()=>{for(const [id,t] of [...timers])if(t.delay===250){timers.delete(id);t.fn()}await new Promise(r=>setImmediate(r));};
 const map={getSource:id=>sources.get(id),getLayer:id=>layers.get(id),addSource(id,v){sources.set(id,{data:v.data,setData(x){this.data=x}})},addLayer(v){layers.set(v.id,v)},setLayoutProperty(id,k,v){layers.get(id)[k]=v},setPaintProperty(id,k,v){layers.get(id)[k]=v},getPitch:()=>0,getZoom:()=>15,easeTo(){}};
 const window={RoadGeometry:G,navigator:{get onLine(){return !offline}},addEventListener:(n,f)=>handlers[n]=f};
 const context={window,map,LaneGuide:L,console,AbortController,URLSearchParams,Date:{now:()=>now},setTimeout:(fn,delay)=>{timers.set(++seq,{fn,delay});return seq;},clearTimeout:id=>timers.delete(id),document:{getElementById:id=>nodes[id]??=({textContent:'',hidden:true,setAttribute(k,v){this[k]=v}}),querySelector:()=>({clientHeight:800})},fetch:async(url,opts)=>{requests++;assert.equal(opts.cache,'no-store');if(fail)throw Error('fixture');return {ok:true,json:async()=>({elements:[{type:'way',tags:{highway:'residential',oneway,destination:'North'},geometry:[{lon:101.7,lat:3.1},{lon:101.7,lat:3.104}]}]})}}};
 vm.runInNewContext(fs.readFileSync(require.resolve('../assets/road-view'),'utf8'),context);
 const R=window.RoadView,point=[101.7,3.1],route={geometry:{coordinates:[point,[101.7,3.104]]}};
 assert(R.enable(route,point));await tick();assert.equal(requests,1);assert.equal(nodes.mappedSign.hidden,false);
 now+=60000;R.update(point,0);await tick();assert.equal(requests,1);
 // Provider later changes one-way to two-way. Same location, expired evidence.
 now+=15*60000;oneway='no';R.update(point,0);assert.equal(nodes.mappedSign.hidden,true);await tick();assert.equal(requests,2);assert.equal(nodes.mappedSign.hidden,true);
 now+=16*60000;offline=true;handlers.offline();R.update(point,0);await tick();assert.equal(requests,2);assert.match(nodes.roadViewStatus.textContent,/expired/);
 offline=false;handlers.online();await tick();assert.equal(requests,3);assert.equal(nodes.mappedSign.hidden,true);
 // Repeated fixes after an error cannot produce a rapid retry loop.
 now+=16*60000;fail=true;R.update(point,0);await tick();assert.equal(requests,4);for(let i=0;i<20;i++)R.update(point,0);await tick();assert.equal(requests,4);
 now+=60000;fail=false;R.update(point,0);await tick();assert.equal(requests,5);
 R.disable();assert.equal(timers.size,0);
});
