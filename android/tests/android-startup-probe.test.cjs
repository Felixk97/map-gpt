'use strict';
const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const file=process.argv[2]||'android/app/build/generated/offlineAssets/workspace/home/index.html';
const extract=h=>h.slice(h.indexOf('function initMap(){'),h.indexOf('function mapStartupFailed(err)'));
function setup(h,{online=false}={}){
 let now=0,colors=0,checks=0,featureReads=0,ready=false,failed=false,next=0,styleChanges=0;
 const listeners={},timers=new Map(),elements=new Map();
 function el(id){if(!elements.has(id))elements.set(id,{});return elements.get(id);}
 class Event{constructor(name){this.type=name;}}
 class MapMock{on(n,fn){listeners[n]=fn;}getCanvas(){return {clientWidth:30,clientHeight:30}}queryRenderedFeatures(){featureReads++;return [{}];}getStyle(){return {layers:[]};}addControl(){}getSource(){return null;}getLayer(){return null;}setStyle(){styleChanges++;}}
 const c={map:null,mapProvider:null,mapErrorDetail:"",androidMapPixelRatio:()=>1,syncAndroidMapResize(){},window:{maplibregl:{Map:MapMock,NavigationControl:class{}},dispatchEvent(){},addEventListener(){}},location:{href:'https://jalantuju.netlify.app/'},center:[101,3],URL,$:el,MapHealth:{basicStyle:()=>({}),samplePixels(){checks++;return {colors};}},performance:{now:()=>now},navigator:{onLine:online},setTimeout(fn,d){timers.set(++next,{fn,d});return next;},clearTimeout:id=>timers.delete(id),mapStartupTimer:null,Event,CustomEvent:Event,sessionStorage:{removeItem(){}},status(){},mapAvailability(s){ready=s==='ready';failed=s==='failed';},bindWeatherMap(){},networkVisible:false};
 vm.runInNewContext(extract(h)+';initMap()',c);
 return {fire:(event,t,v)=>{now=t;listeners[event](v);},paint:v=>{colors=v;},counts:()=>[checks,featureReads],result:()=>({ready,failed,styleChanges}),timer:(d,t)=>{now=t;const found=[...timers].find(([,x])=>x.d===d);assert.ok(found,'timer '+d);timers.delete(found[0]);found[1].fn();}};
}
const staged=fs.readFileSync(file,'utf8');
const s=setup(staged);
for(let t=0;t<1000;t+=10){s.fire('render',t);s.fire('idle',t,{type:'idle'});}
assert.deepEqual(s.counts(),[5,0]);assert.equal(s.result().ready,false);
s.paint(24);s.fire('load',1001);assert.deepEqual(s.counts(),[6,1]);assert.equal(s.result().ready,true);
for(let t=1100;t<1250;t+=10)s.fire('render',t);
assert.deepEqual(s.counts(),[6,1]);
const quiet=setup(staged);quiet.fire('render',400);quiet.paint(24);quiet.fire('idle',402,{type:'idle'});
assert.equal(quiet.result().ready,false);quiet.timer(500,500); // poll also gates duplicate
assert.equal(quiet.result().ready,false);quiet.timer(198,600);assert.equal(quiet.result().ready,true);
const last=setup(staged);last.fire('render',4960);last.paint(24);last.timer(5000,5000);
assert.deepEqual(last.result(),{ready:true,failed:false,styleChanges:0});
const blank=setup(staged);blank.fire('render',4960);blank.timer(5000,5000);
assert.deepEqual(blank.result(),{ready:false,failed:true,styleChanges:0});
const fallback=setup(staged,{online:true});fallback.fire('render',34990);fallback.timer(35000,35000);assert.equal(fallback.result().styleChanges,1);
fallback.paint(24);fallback.fire('sourcedata',35001,{sourceDataType:'content'});fallback.fire('render',35001);assert.equal(fallback.result().ready,true);
console.log('Android startup probe: coalesced render/idle, immediate load, quiet final paint, final deadline, blank rejection and fallback all passed.');
