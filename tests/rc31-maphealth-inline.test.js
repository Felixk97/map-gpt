'use strict';
const {test}=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs'),path=require('node:path');
const html=fs.readFileSync(path.join(__dirname,'../index.html'),'utf8');
const script=Array.from(html.matchAll(/<script>([\s\S]*?)<\/script>/g)).map(m=>m[1]).find(s=>s.includes('function initMap(){'));
const init=script.slice(script.indexOf('const MapHealth ='),script.indexOf('const $=id'));
test('homepage defines MapHealth in the same script before map startup, without external health-script request',()=>{
 assert(script);assert(init.startsWith('const MapHealth ='));assert(!/src="[^\"]*map-health\.js/.test(html));
 for(const commonjs of [false,true]){const ctx={window:{},...(commonjs?{module:{exports:{}}}:{})};vm.runInNewContext(init+';globalThis.actual=MapHealth;',ctx);assert.equal(ctx.window.MapHealth,ctx.actual);for(const name of ['basicStyle','rendered','samplePixels','rasterTileReady','providerError'])assert.equal(typeof ctx.actual[name],'function');assert.equal(ctx.actual.basicStyle().sources['basic-osm'].type,'raster');}
});
test('inline helper matches maintained external helper and checks real feature availability',()=>{
 const ctx={window:{}};vm.runInNewContext(init,ctx);const H=ctx.window.MapHealth;const external=require('../assets/map-health.js');assert.deepEqual(Object.keys(H).sort(),Object.keys(external).sort());const map={getCanvas:()=>({clientWidth:800,clientHeight:400}),getStyle:()=>({layers:[{id:'road',source:'openmaptiles',type:'line'}]}),queryRenderedFeatures:()=>[{}]};assert.equal(H.rendered(map),true);map.queryRenderedFeatures=()=>[];assert.equal(H.rendered(map),false);
});
