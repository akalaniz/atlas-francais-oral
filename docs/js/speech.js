export const frenchVoices=()=>globalThis.speechSynthesis?.getVoices().filter(v=>/^fr([-_]|$)/i.test(v.lang)).sort((a,b)=>Number(b.localService)-Number(a.localService))||[];
export function speak(text,rate=.9,voiceName=''){
 const voices=frenchVoices();if(!globalThis.speechSynthesis||!voices.length)throw Error('No French voice is available. Install a French voice in your device settings, or use text practice.');
 speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(text);u.lang='fr-FR';u.voice=voices.find(v=>v.name===voiceName)||voices[0];u.rate=rate;speechSynthesis.speak(u);return u;
}
export function transcribe(onText,onError){
 const Recognition=globalThis.SpeechRecognition||globalThis.webkitSpeechRecognition;
 if(!Recognition)throw Error('Transcription is unavailable in this browser. Respond aloud and use self-assessment.');
 const r=new Recognition();r.lang='fr-FR';r.interimResults=false;r.maxAlternatives=1;r.onresult=e=>onText(e.results[0][0].transcript);r.onerror=e=>onError('Transcription stopped: '+e.error+'. You can still assess your spoken response.');r.start();return r;
}
