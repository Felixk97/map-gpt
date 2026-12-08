/* One explicitly confirmed, device-local parking reference. No network or background tracking. */
(function(root,factory){const node=typeof module==='object'&&module.exports;const api=factory(node?require('./smart-tools'):root.SmartTools,node?require('./destination-access'):root.DestinationAccess);if(node)module.exports=api;else root.ParkedVehicle=api;})(globalThis,(S,D)=>{'use strict';
const KEY='marauder.parked.vehicle.v1';
function valid(p){return !!(p&&S.point(p.coord)&&Number.isFinite(p.accuracy)&&p.accuracy>0&&p.accuracy<=15&&Number.isFinite(p.time)&&p.time>0&&typeof p.note==='string'&&p.note.length<=120);}
function read(storage){try{const p=JSON.parse(storage.getItem(KEY)||'null');return valid(p)?p:null;}catch{return null;}}
function save(storage,fix,note='',now=Date.now()){if(!D.walkFix(fix,'drive',now))throw Error('Fresh stationary GPS within 15 m accuracy required.');const p={coord:fix.coord.slice(),accuracy:fix.accuracy,time:fix.time,note:String(note).trim().slice(0,120)};storage.setItem(KEY,JSON.stringify(p));return p;}
function clear(storage){storage.removeItem(KEY);}
function same(a,b){return valid(a)&&valid(b)&&a.time===b.time&&a.accuracy===b.accuracy&&a.note===b.note&&a.coord.every((v,i)=>v===b.coord[i]);}
function canReturn(fix,mode,park,now=Date.now()){return valid(park)&&D.walkFix(fix,mode,now)&&S.dist(fix.coord,park.coord)>=1&&S.dist(fix.coord,park.coord)<=1200;}
return {read,save,clear,same,canReturn};});
