'use strict';const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),os=require('node:os'),path=require('node:path'),cp=require('node:child_process');
const A=require('../../assets/offline-area'), R=require('../../assets/regional-route'), N=require('../workspace/native-graph-adapter');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'native-parity-'));
const java=path.resolve(__dirname,'../app/src/main/java/com/maraudersmap/navigation/NativeRouteSearch.java');
cp.execFileSync('javac',['-d',dir,java,path.join(__dirname,'NativeGraphParityRunner.java')]);
process.on('exit',()=>fs.rmSync(dir,{recursive:true,force:true}));
const p=[[101.7,3.1],[101.701,3.1],[101.702,3.1],[101.701,3.101]];
const way=(id,ids,tags={})=>({type:'way',id,nodes:ids,tags:{highway:'residential',...tags},geometry:ids.map(i=>({lon:p[i-1][0],lat:p[i-1][1]}))});
const rule=(type,from=1,to=2)=>({type:'relation',id:99,tags:{type:'restriction',restriction:type},members:[{type:'way',ref:from,role:'from'},{type:'node',ref:2,role:'via'},{type:'way',ref:to,role:'to'}]});
const base=(extra=[],tags={})=>[A.normalize({elements:[way(1,[1,2]),way(2,[2,3],tags),way(3,[2,4]),way(4,[4,3]),...extra]},p[1],1000,'Synthetic saved area',1)];
function parity(areas,from,to,prefs={}){const g=N.prepare(areas,from,to,prefs),result=cp.execFileSync('java',['-cp',dir,'com.maraudersmap.navigation.NativeGraphParityRunner'],{input:N.encode(g),encoding:'utf8',timeout:10000}).trim().split('\n');let ref;try{ref=R.plan(areas,from,to,prefs)}catch(e){assert.match(e.message,/No connected/);assert.equal(result[0],'no-path 0.0');return;}assert.match(result[0],/^found /);assert.ok(Math.abs(Number(result[0].split(' ')[1])-ref.distance)<1e-7);const ids=result[1].split(' ').map(Number),es=ids.map(i=>g.edges[i]);assert.deepEqual([g.coords[es[0].from],...es.map(e=>g.coords[e.to])],ref.points);}
test('native graph parity with saved-section normalization and road restrictions',()=>{parity(base(),p[0],p[2]);parity(base([rule('no_straight_on')]),p[0],p[2]);parity(base([rule('only_right_turn',1,3)]),p[0],p[2]);parity(base([],{oneway:'yes'}),p[2],p[0]);parity(base([],{access:'private'}),p[0],p[2]);parity(base([],{toll:'yes'}),p[0],p[2],{motorway:true,allowToll:false});parity(base([],{toll:'yes'}),p[0],p[2],{motorway:true,allowToll:true});});
test('native adapter rejects missing coverage and disconnected roads',()=>{assert.throws(()=>N.prepare(base(),[100,3],p[2]),/coverage/);const a=[A.normalize({elements:[way(1,[1,2]),way(2,[2,3],{oneway:'yes'})]},p[1],1000,'One way',1)];parity(a,p[2],p[0]);});

test('parallel mapped ways are ambiguous even if the node path and distance agree',()=>{const a=base([way(5,[1,2])]);const ref=R.plan(a,p[0],p[2],{});const result=N.comparison(a,p[0],p[2],{},ref);assert.ok(result);assert.equal(result.expected,null);});
