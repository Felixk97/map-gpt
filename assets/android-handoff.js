(function(root){'use strict';
 function intent(coord){if(!Array.isArray(coord)||coord.length!==2||!coord.every(Number.isFinite)||Math.abs(coord[0])>180||Math.abs(coord[1])>90)return null;
   return `intent://drive/?lat=${coord[1].toFixed(6)}&lon=${coord[0].toFixed(6)}#Intent;scheme=maraudersmap;package=com.maraudersmap.navigation;end`;
 }
 function eligible({android,online,active,stops,offline,coord}){return android===true&&online===true&&active===false&&stops===false&&offline===false&&intent(coord)!==null;}
 const api={intent,eligible};if(typeof module==='object'&&module.exports)module.exports=api;else root.AndroidHandoff=api;
})(typeof globalThis==='object'?globalThis:this);
