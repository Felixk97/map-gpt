(function(){'use strict';
// Explicit user-initiated native dialler links; no GPS, lookup or storage.
for(const selector of ['.brand','#transitGuide > header','#lanePanel .nav-main-actions']){
 const parent=document.querySelector(selector);if(!parent||parent.querySelector('a.em-trigger'))continue;
 const call=document.createElement('a');call.className='em-trigger';call.href='tel:999';call.textContent=selector==='#lanePanel .nav-main-actions'?'SOS 999':'SOS';call.setAttribute('aria-label','Call 999 — Malaysia emergency services');
 parent.append(call);
}
})();
