export const SKILLS=['recognition','listening','production','oral','pragmatics'];
export const DAY=86400000;
export const normalize=s=>String(s??'').normalize('NFC').toLocaleLowerCase().replace(/[’‘]/g,"'").replace(/[\p{P}\p{S}]/gu,' ').replace(/\s+/g,' ').trim();
export const emptyState=()=>({version:1,events:[],sessions:[],discoveries:[],settings:{language:'english',newRatio:.3,theme:'light',rate:.9}});
export function schedule(previous,rating,now=Date.now()){
 if(!['again','hard','good','easy'].includes(rating))throw Error('Invalid rating');
 const p=previous||{repetitions:0,interval:0,ease:2.5,lapses:0};
 const q={again:1,hard:3,good:4,easy:5}[rating];
 const ease=Math.max(1.3,p.ease+.1-(5-q)*(.08+(5-q)*.02));
 const repetitions=rating==='again'?0:p.repetitions+1;
 let interval=rating==='again'?1:repetitions===1?1:repetitions===2?6:Math.max(1,Math.round(p.interval*ease));
 if(rating==='hard')interval=Math.max(1,Math.round(interval*.6));
 if(rating==='easy')interval=Math.max(4,Math.round(interval*1.3));
 return {repetitions,interval,ease,lapses:p.lapses+(rating==='again'?1:0),due:now+interval*DAY,last:now,rating};
}
export function schedules(state){
 const map={};
 for(const e of [...state.events].sort((a,b)=>a.at-b.at||a.eventId.localeCompare(b.eventId))){const k=e.expressionId+'|'+e.skill;map[k]=schedule(map[k],e.rating,e.at);}
 return map;
}
export const mastered=s=>!!s&&s.repetitions>=3&&s.interval>=21&&['good','easy'].includes(s.rating);
export function status(card,map,skill='recognition'){
 const s=map[card.id+'|'+skill];return !s?'untested':mastered(s)?'mastered':s.rating==='again'||s.rating==='hard'?'weak':'learning';
}
export function filterCards(cards,{query='',cluster='',register='',mastery='',skill='recognition',construction=false,language=''}={},map={}){
 const q=normalize(query);
 return cards.filter(c=>(!q||normalize([c.french,c.english,c.italian,c.spanish,c.core_chunk,c.pragmatic_meaning].join(' ')).includes(q))&&(!cluster||c.semantic_cluster_ids.includes(cluster))&&(!register||c.register===register)&&(!mastery||status(c,map,skill)===mastery)&&(!construction||c.core_chunk)&&(!language||c[language]));
}
export function selectQueue(cards,map,{skill='recognition',count=20,newRatio=.3,weights={},random=Math.random,now=Date.now(),dueOnly=false}={}){
 const weighted=list=>list.map(c=>{const s=map[c.id+'|'+skill];const w=Math.max(1,...c.semantic_cluster_ids.map(id=>weights.clusters?.[id]??1))*(weights.tiers?.[c.learning_tier]??1)*(weights.registers?.[c.register]??1)*(s&&['hard','again'].includes(s.rating)?(weights.weak??3):1);return {c,key:-Math.log(Math.max(.000001,random()))/Math.max(.001,w)};}).sort((a,b)=>a.key-b.key).map(x=>x.c);
 const fresh=weighted(cards.filter(c=>!map[c.id+'|'+skill]));
 const review=weighted(cards.filter(c=>{const s=map[c.id+'|'+skill];return s&&(!dueOnly||s.due<=now);}));
 const n=Math.min(fresh.length,Math.round(count*newRatio));let out=[...fresh.slice(0,n),...review.slice(0,count-n)];
 const used=new Set(out.map(c=>c.id));out.push(...[...review,...fresh].filter(c=>!used.has(c.id)).slice(0,count-out.length));
 return weighted(out).slice(0,count);
}
export function makeQuestion(card,mode,language='english',all=[]){
 const skill={recognition:'recognition',production:'production',cluster:'recognition',listening:'listening',oral:'oral',construction:'production',exam:'recognition'}[mode]||'recognition';
 const produce=['production','oral'].includes(skill);
 if(!card[language])return null;
 const answers=produce?[card.french,...(card.accepted_answers?.french||[])]:[card[language],...(card.accepted_answers?.[language]||[])];
 return {id:card.id,type:'language-free-response',skill,mode,language,prompt:produce?card[language]:card.french,answers,context:card.pragmatic_meaning||card.social_context||null};
}
export function checkAnswer(answer,accepted){return !!normalize(answer)&&accepted.some(a=>normalize(a)===normalize(answer));}
export function stats(cards,state){
 const map=schedules(state),ids=new Set(cards.map(c=>c.id)),events=state.events.filter(e=>ids.has(e.expressionId));
 const accuracy={};
 for(const skill of SKILLS){const es=events.filter(e=>e.skill===skill&&typeof e.correct==='boolean');accuracy[skill]={correct:es.filter(e=>e.correct).length,total:es.length,value:es.length?es.filter(e=>e.correct).length/es.length:null};}
 return {map,encountered:new Set(events.map(e=>e.expressionId)).size,mastered:cards.filter(c=>['recognition','production','listening','oral'].every(s=>mastered(map[c.id+'|'+s]))).length,due:Object.entries(map).filter(([key,s])=>ids.has(key.split('|')[0])&&s.due<=Date.now()).length,accuracy};
}
export function coverage(cards,clusters,map,skill='recognition'){
 return clusters.map(c=>{const cs=cards.filter(x=>x.semantic_cluster_ids.includes(c.id));const tested=cs.filter(x=>status(x,map,skill)!=='untested');const strong=cs.filter(x=>status(x,map,skill)==='mastered');return {...c,count:cs.length,population:!cs.length?'unpopulated':cs.length<10?'partial':'well-populated',tested:tested.length,mastered:strong.length,mastery:!tested.length?'untested':strong.length===cs.length?'mastered':tested.some(x=>status(x,map,skill)==='weak')?'weak':'learning'};});
}
export function validateState(s){
 if(!s||s.version!==1||!Array.isArray(s.events)||!Array.isArray(s.sessions)||!Array.isArray(s.discoveries))throw Error('Expected an Atlas progress backup (version 1).');
 const id=x=>typeof x==='string'&&x.length>0&&x.length<200;
 for(const e of s.events)if(!id(e.eventId)||!id(e.expressionId)||!SKILLS.includes(e.skill)||!['again','hard','good','easy'].includes(e.rating)||!Number.isFinite(e.at)||e.at<0||(e.correct!==null&&typeof e.correct!=='boolean'))throw Error('Invalid review event.');
 for(const v of s.sessions)if(!id(v.id)||!Number.isFinite(v.minutes)||v.minutes<=0||typeof v.date!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(v.date)||typeof v.series!=='string'||typeof v.episode!=='string'||typeof v.genre!=='string')throw Error('Invalid viewing session.');
 for(const d of s.discoveries)if(!id(d.id)||!id(d.sessionId)||typeof d.french!=='string'||d.french.length>20000||!s.sessions.some(v=>v.id===d.sessionId))throw Error('Invalid discovery or missing viewing session.');
 return s;
}
export function mergeState(a,b){
 validateState(b);
 const merge=(x,y,key)=>[...new Map([...x,...y].map(e=>[e[key],e])).values()];
 return {...a,events:merge(a.events,b.events,'eventId'),sessions:merge(a.sessions,b.sessions,'id'),discoveries:merge(a.discoveries,b.discoveries,'id')};
}
export function trackerStats(state,cards=[]){
 const known=new Set(cards.map(c=>normalize(c.french))),seen=new Set();let newCount=0,repeated=0;
 const sessions=[...state.sessions].sort((a,b)=>a.date.localeCompare(b.date)||a.id.localeCompare(b.id));
 const history=sessions.map((s,i)=>{const ds=state.discoveries.filter(d=>d.sessionId===s.id);for(const d of ds){const key=normalize(d.french);if(known.has(key)||seen.has(key))repeated++;else newCount++;seen.add(key);} const recent=sessions.slice(Math.max(0,i-6),i+1);const count=state.discoveries.filter(d=>recent.some(v=>v.id===d.sessionId)).length;const hours=recent.reduce((a,b)=>a+b.minutes,0)/60;return {...s,count:ds.length,rate:ds.length/(s.minutes/60),moving:hours?count/hours:0};});
 const hours=sessions.reduce((a,s)=>a+s.minutes,0)/60;
 return {hours,rate:hours?state.discoveries.length/hours:null,newCount,repeated,history};
}
export function conversationPackage(cards,clusters,state,count=15){
 const map=schedules(state);const targets=selectQueue(cards,map,{skill:'oral',count:Math.min(20,Math.max(10,count)),newRatio:.2});
 const weak=coverage(cards,clusters,map,'oral').filter(c=>c.mastery==='weak').map(c=>c.name);
 const errors=state.events.filter(e=>e.rating==='again'||e.correct===false).slice(-20).map(e=>({expressionId:e.expressionId,skill:e.skill,answer:e.answer||null}));
 return {version:1,instructions:'Act as an advanced oral French conversational partner. Use realistic adult situations, varying register, emotion and tone. Ask one question at a time. Elicit the targets without revealing them first. Preserve slang and explicit language when context warrants. Explain pragmatic contrasts, using English, Italian or Spanish as useful. Never treat transcription as a pronunciation score. At the end, return a JSON assessment with version:1 and events:[{eventId: a unique string, expressionId, skill:oral or pragmatics, rating:again/hard/good/easy, at:Unix milliseconds, correct:null}], sessions:[], discoveries:[]. Use only target IDs; distinguish self-assessment from observed evidence.',weak_clusters:weak,targets:targets.map(c=>({id:c.id,french:c.french,english:c.english,italian:c.italian,spanish:c.spanish,pragmatic_meaning:c.pragmatic_meaning,situation:c.social_context||c.communicative_intent||'Ask the learner for an everyday context.'})),recent_errors:errors};
}
