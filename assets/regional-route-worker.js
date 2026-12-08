'use strict';
importScripts('smart-tools.js','offline-area.js','regional-route.js');
self.onmessage=e=>{try{const {areas,from,to,options}=e.data;self.postMessage({ok:true,route:RegionalRoute.plan(areas,from,to,options)});}catch(err){self.postMessage({ok:false,error:String(err.message||'No route found').slice(0,300)});}};
