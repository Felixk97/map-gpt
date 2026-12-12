const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const read=p=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
const ui=read('assets/emergency-ui.js'),offline=read('offline.html'),worker=read('offline-worker.js'),init=read('assets/offline-init.js');
assert.match(ui,/call.href='tel:999'/);for(const s of ['.brand','#transitGuide > header','#lanePanel .nav-main-actions'])assert.ok(ui.includes(s));
assert.doesNotMatch(ui,/fetch\(|geolocation|clipboard|localStorage|\.click\(/);assert.match(read('emergency.html'),/href="tel:999"/);assert.match(offline,/href="tel:999"/);assert.doesNotMatch(read('index.html'),/src="\.\/assets\/emergency\.js"/);for(const s of [worker,init]){assert(s.includes(JSON.parse(read('RELEASE_VERSION.json')).offlineCache));assert(Number(JSON.parse(read('RELEASE_VERSION.json')).offlineCache.split('v').at(-1))>=64);assert.doesNotMatch(s,/assets\/emergency\.js'/);assert.match(s,/emergency\.html/)}
