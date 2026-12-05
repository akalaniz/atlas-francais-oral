import {emptyState,validateState,mergeState} from './engine.js';
const KEY='atlas-francais-progress-v1';
export function load(storage=globalThis.localStorage){const raw=storage.getItem(KEY);if(!raw)return emptyState();const s=validateState(JSON.parse(raw));return {...emptyState(),...s,settings:{...emptyState().settings,...s.settings}};}
export function save(state,storage=globalThis.localStorage){validateState(state);storage.setItem(KEY,JSON.stringify(state));}
export function importProgress(current,text){if(text.length>20_000_000)throw Error('Backup exceeds 20 MB.');return mergeState(current,JSON.parse(text));}
export function download(name,value,type='application/json'){const text=typeof value==='string'?value:JSON.stringify(value,null,2);const url=URL.createObjectURL(new Blob([text],{type}));const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
