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

// Deterministic clock: exercise silent GPS providers without waiting 24 seconds.
function fakeGps(){
 let now=0,id=0;const jobs=new Map(),watch=[],shots=[],stopped=[];
 const clock={setTimeout(fn,ms){jobs.set(++id,{fn,at:now+ms,repeat:0});return id;},setInterval(fn,ms){jobs.set(++id,{fn,at:now+ms,repeat:ms});return id;},clearTimeout(k){jobs.delete(k);},clearInterval(k){jobs.delete(k);}};
 const tick=ms=>{const end=now+ms;while(true){const next=[...jobs.entries()].filter(([,j])=>j.at<=end).sort((a,b)=>a[1].at-b[1].at)[0];if(!next)break;const [k,j]=next;now=j.at;if(j.repeat)j.at+=j.repeat;else jobs.delete(k);j.fn();}now=end;};
 const geo={getCurrentPosition(ok,err){shots.push({ok,err});},watchPosition(ok,err){watch.push({ok,err});return watch.length;},clearWatch(k){stopped.push(k);}};
 return {geo,clock,tick,watch,shots,stopped,jobs};
}
test('silent initial GPS provider retries once then releases temporary watcher',async()=>{
 const f=fakeGps();const a=H.acquireAccurateFix({...f,current:()=>true,validate:p=>p.good?p:null});
 f.tick(8000);assert.equal(f.watch.length,1);f.shots[0].err({code:3});assert.equal(f.watch.length,1);
 f.watch[0].ok({good:false});f.watch[0].ok({good:true});assert.deepEqual(await a.promise,{good:true});
 assert.deepEqual(f.stopped,[1]);assert.equal(f.jobs.size,0);
});
test('silent temporary GPS watch is cancelled within 250ms of a journey edit',async()=>{
 const f=fakeGps();let current=true;const a=H.acquireAccurateFix({...f,current:()=>current,validate:p=>p});
 const rejected=assert.rejects(a.promise,/cancelled/);f.shots[0].err({code:3});current=false;f.tick(250);await rejected;
 assert.deepEqual(f.stopped,[1]);f.watch[0].ok({good:true});assert.equal(f.jobs.size,0);
});
test('permission denial never starts retry and timeout cannot leak watchers',async()=>{
 const f=fakeGps();const a=H.acquireAccurateFix({...f,current:()=>true,validate:()=>null});
 const denied=assert.rejects(a.promise,/permission denied/);f.shots[0].err({code:1});await denied;assert.equal(f.watch.length,0);assert.equal(f.jobs.size,0);
 const g=fakeGps();const b=H.acquireAccurateFix({...g,current:()=>true,validate:()=>null});const timeout=assert.rejects(b.promise,/accurate GPS/);g.tick(24000);await timeout;assert.equal(g.watch.length,1);assert.deepEqual(g.stopped,[1]);assert.equal(g.jobs.size,0);
});
test('cancelled before first reading ignores late GPS callbacks',async()=>{
 const f=fakeGps();const a=H.acquireAccurateFix({...f,current:()=>true,validate:p=>p});const cancelled=assert.rejects(a.promise,/cancelled/);a.cancel();f.shots[0].ok({good:true});f.shots[0].err({code:3});await cancelled;assert.equal(f.watch.length,0);assert.equal(f.jobs.size,0);
});


test('new route expands automatically; a manual collapse survives late results',()=>{
 const state=H.createResultPresentation(),first=state.present(1,'routeResults');
 assert.equal(first.expand,true);assert.equal(first.scroll,true);
 state.manual(1,'sheet');assert.equal(state.valid(first.token,1,'routeResults'),false);
 const late=state.present(1,'routeResults');assert.equal(late.expand,false);assert.equal(late.scroll,false);
 const next=state.present(2,'routeResults');assert.equal(next.expand,true);assert.equal(next.scroll,true);
});
test('a manual scroll prevents results jumping back but retains expanded layout',()=>{
 const state=H.createResultPresentation();const first=state.present(5,'railRouteResults');
 state.manual(5,'scroll');assert.equal(state.valid(first.token,5,'railRouteResults'),false);
 const next=state.present(5,'railRouteResults');assert.equal(next.expand,true);assert.equal(next.scroll,false);
 assert.equal(state.valid(next.token,5,'railRouteResults'),true);
});
test('late callbacks and other route epochs cannot suppress new journey presentation',()=>{
 const state=H.createResultPresentation();const old=state.present(8,'routeResults');
 const newer=state.present(9,'railRouteResults');state.manual(8,'sheet');
 assert.equal(state.valid(old.token,8,'routeResults'),false);assert.equal(state.valid(newer.token,9,'railRouteResults'),true);
 const other=state.present(9,'routeResults');assert.equal(other.expand,true);assert.equal(other.scroll,true);
});

test('successful search cache is location, mode and query scoped, bounded and expiring',()=>{
 let t=10;const c=H.createSearchCache({ttl:30,max:2,clock:()=>t});const k=c.key(' KL Sentral ','tips','rail',[101.1234,3.2341]);assert.equal(k,c.key('kl sentral','tips','rail',[101.1234,3.2341]));assert.notEqual(k,c.key('kl sentral','tips','drive',[101.1234,3.2341]));assert.notEqual(k,c.key('kl sentral','tips','rail',[101.1244,3.2341]));
 c.put(k,[]);assert.equal(c.get(k),null);c.put(k,[{name:'KL Sentral'}]);assert.deepEqual(c.get(k),[{name:'KL Sentral'}]);c.put('b',[1]);c.put('c',[2]);assert.equal(c.get(k),null);t=40;assert.equal(c.get('b'),null);c.clear();assert.equal(c.get('c'),null);
});
test('a gesture while the first route result is pending survives its arrival',()=>{
 const state=H.createResultPresentation(),old=state.present(1,'routeResults');
 state.manual(2,'sheet');assert.equal(state.valid(old.token,1,'routeResults'),false);
 assert.equal(state.present(2,'routeResults').expand,false);
 assert.equal(state.present(3,'routeResults').expand,true);
 state.manual(4,'scroll');
 const first=state.present(4,'railRouteResults');assert.equal(first.expand,true);assert.equal(first.scroll,false);
});

test("native bridge detection is release independent and browser safe",()=>{
 for(const n of [171,183,184,185,200,1000])assert.equal(H.isNativeAndroid("Mozilla Android MaraudersMapAndroid/"+n),true);
 for(const ua of ["Android Chrome", "iPhone Safari", "MaraudersMapAndroid/", "NotMaraudersMapAndroid/185", "MaraudersMapAndroid/foo"])assert.equal(H.isNativeAndroid(ua),false);
});
