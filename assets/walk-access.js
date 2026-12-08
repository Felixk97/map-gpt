(function(root,factory){const api=factory();if(typeof module==='object'&&module.exports)module.exports=api;else root.WalkAccess=api;})(globalThis,()=>{'use strict';
const allowed={maximum_incline:[3,6,10,15],maximum_sloped_kerb:[0.03,0.06,0.1],minimum_width:[0.9,1.2,1.5,2],smoothness_type:['good','intermediate','bad']};
function restrictions(value){if(value===undefined)return {};if(!value||typeof value!=='object'||Array.isArray(value))throw Error('Invalid wheelchair preferences');const out={};for(const [k,v] of Object.entries(value)){if(!Object.hasOwn(allowed,k)||!allowed[k].includes(v))throw Error('Invalid wheelchair preference: '+k);out[k]=v;}return out;}
function options(value){const r=restrictions(value);return Object.keys(r).length?{profile_params:{restrictions:r}}:undefined;}
function restPlan(minutes,interval){if(!Number.isFinite(minutes)||minutes<0||![5,10,15,20].includes(interval))return null;return Math.max(0,Math.ceil(minutes/interval)-1);}
function finalOutdoor(j,l){return !!(l?.kind==='walk'&&l.accessRole==='exit'&&l.routedViaAccess&&Array.isArray(l.routeGeometry)&&l.routeGeometry.length>=2&&j?.legs?.at(-1)===l);}
function label(r){return Object.entries(restrictions(r)).map(([k,v])=>({maximum_incline:'Max slope '+v+'%',maximum_sloped_kerb:'Max mapped sloped kerb '+Math.round(v*100)+' cm',minimum_width:'Min mapped width '+v+' m',smoothness_type:'Minimum surface smoothness '+v})[k]).join(' · ');}
return {restrictions,options,restPlan,finalOutdoor,label};});
