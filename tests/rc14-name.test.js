const test=require('node:test'),assert=require('node:assert/strict'),C=require('../assets/custom-region');
const center=[100.73,4.85],place=(name,coords,kind='town',sourceLayer='place')=>({sourceLayer,properties:{name,class:kind},geometry:{type:'Point',coordinates:coords}});
test('custom map names come from nearby place labels, not POIs, roads or distant towns',()=>{assert.equal(C.suggestedName(center,12000,12000,[place('Road',center,'town','transportation_name'),place('Cafe',center,'cafe'),place('Far town',[101,5]),place('Taiping',[100.735,4.85])]),'Taiping');});
test('missing or invalid place labels fall back to confirmed coordinates',()=>{assert.equal(C.suggestedName(center,12000,12000,[place('Bad',[null,4]),place('Far',[101,5])]),'Area 4.8500, 100.7300');});
