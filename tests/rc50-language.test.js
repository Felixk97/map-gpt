'use strict';
const test=require('node:test'),assert=require('node:assert/strict'),N=require('../assets/navigation');
const event=(title,source='Mapbox')=>({title,source,road:'Jalan Kerinchi',lanes:[{valid:false},{valid:true}],exit:''});
test('structured maneuver translation retains road and compatible lane indexes',()=>{const e=event('turn right');assert.match(N.localizedInstruction(e,'ms').text,/Belok kanan.*Jalan Kerinchi.*Lorong 2 dari kiri/);assert.match(N.localizedInstruction(e,'zh').text,/右转.*Jalan Kerinchi.*第 2 车道/);assert.equal(N.voicePrompt(e,100,'soon',null,'zh').locale,'zh-CN');});
test('unrecognized provider instructions retain wording and English speech',()=>{const e=event('Keep right at the sign','TomTom');assert.equal(N.localizedTitle(e,'ms').text,e.title);assert.equal(N.voicePrompt(e,100,'soon',null,'ms').locale,'en-GB');assert.match(N.voicePrompt(e,100,'soon',event('turn right'),'ms').text,/Keep right at the sign.*Then turn right/i);});
test('roundabout exit is preserved; offline geometry is never translated as verified instructions',()=>{assert.match(N.localizedTitle(event('At roundabout, take exit 3'),'zh').text,/3/);assert.equal(N.localizedTitle(event('Mapped path bends right','Downloaded geometry · not verified'),'ms').lang,'en');});
test('untranslated optional turn does not silence the immediate local-language turn',()=>{
 const unknown=event('Keep right at the sign','TomTom');
 for(const [lang,locale,first,second] of [['ms','ms-MY',/Belok kanan/,/Kemudian .*kiri/i],['zh','zh-CN',/右转/,/然后.*左转/]]){
  const result=N.voicePrompt(event('turn right'),45,'near',unknown,lang);
  assert.equal(result.locale,locale);
  assert.match(result.text,first);
  assert.doesNotMatch(result.text,/Keep right at the sign/i);
  assert.match(N.voicePrompt(event('turn right'),45,'near',event('turn left'),lang).text,second);
 }
 assert.match(N.voicePrompt(event('turn right'),45,'near',unknown,'en').text,/Then Keep right at the sign/i);
});
