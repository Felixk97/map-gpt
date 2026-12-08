'use strict';
function coordinates(s){if(typeof s!=='string'||s.length>60||!/^[-+]?\d+(?:\.\d+)?[,]([-+]?\d+(?:\.\d+)?)$/.test(s))return null;const p=s.split(',').map(Number);return p.every(Number.isFinite)&&Math.abs(p[0])<=180&&Math.abs(p[1])<=90?p:null;}
function departure(s){if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(s))return false;const d=new Date(s+':00Z');return Number.isFinite(d.getTime())&&d.toISOString().slice(0,16)===s;}
function exclusions(s){if(s===undefined)return [];if(typeof s!=='string'||s.length>8192)return null;try{const a=JSON.parse(s);return Array.isArray(a)&&a.length<=20&&a.every(x=>typeof x==='string'&&x.length<=150)?a:null;}catch{return null;}}
module.exports={coordinates,departure,exclusions};
