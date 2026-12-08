const assert=require('node:assert/strict'),N=require('../assets/navigation'),L=require('../assets/lanes');
const coords=[[101.7,3.1],[101.7,3.101],[101.701,3.101],[101.702,3.102]];
const r={geometry:{coordinates:coords},legs:[{steps:[{name:'Example road',maneuver:{location:coords[1],type:'turn',modifier:'right'},intersections:[]},{name:'Next road',maneuver:{location:coords[2],type:'turn',modifier:'left'},intersections:[]}]}]};
let e=N.turns(r,L);assert.equal(e.length,2);assert.equal(e[0].title,'turn right');assert.equal(e[0].lanes.length,0);assert.match(N.instruction(e[0]),/turn right/);assert(e[0].offset<e[1].offset);
r.legs[0].steps[0].intersections=[{location:coords[1],lanes:[{indications:['right'],valid:true}]}];e=N.turns(r,L);assert.equal(e.length,2);assert.equal(e[0].lanes.length,1);assert.equal(e[1].lanes.length,0);console.log('V21: provider turns with and without lane data; no duplicate lane and turn prompt');
