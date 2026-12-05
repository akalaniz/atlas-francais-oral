import test from 'node:test';import assert from 'node:assert/strict';
import {frenchVoices,speak,transcribe} from '../docs/js/speech.js';
test('Speech gracefully handles missing voices and prefers local French voices',()=>{
 globalThis.speechSynthesis={getVoices:()=>[]};assert.throws(()=>speak('Bonjour'),/No French voice/);
 const local={name:'Local French',lang:'fr-FR',localService:true},remote={name:'Remote French',lang:'fr-CA',localService:false};let spoken;
 globalThis.speechSynthesis={getVoices:()=>[remote,{name:'English',lang:'en-US'},local],cancel(){},speak(u){spoken=u;}};
 globalThis.SpeechSynthesisUtterance=class{constructor(text){this.text=text;}};
 assert.equal(frenchVoices()[0],local);speak('Ça va ?',.8);assert.equal(spoken.voice,local);assert.equal(spoken.rate,.8);assert.equal(spoken.text,'Ça va ?');
});
test('Optional transcription handles unavailable and error states without scoring',()=>{
 delete globalThis.SpeechRecognition;delete globalThis.webkitSpeechRecognition;assert.throws(()=>transcribe(()=>{},()=>{}),/unavailable/);
 let text,error;globalThis.SpeechRecognition=class{start(){this.started=true;}stop(){}};
 const r=transcribe(t=>text=t,e=>error=e);assert.equal(r.lang,'fr-FR');assert(r.started);r.onresult({results:[[{transcript:'Je pars.'}]]});assert.equal(text,'Je pars.');r.onerror({error:'not-allowed'});assert.match(error,/not-allowed/);
});
