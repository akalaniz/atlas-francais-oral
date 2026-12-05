// Run against a disposable local browser profile; never touches personal browser data.
import assert from 'node:assert/strict';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(process.env.ATLAS_PLAYWRIGHT_PATH?pathToFileURL(process.env.ATLAS_PLAYWRIGHT_PATH).href:'playwright');
const browser=await chromium.launch({headless:true,...(process.env.ATLAS_BROWSER?{executablePath:process.env.ATLAS_BROWSER}:{})});
const base=process.env.ATLAS_URL||'http://127.0.0.1:8765/';
const context=await browser.newContext({viewport:{width:1440,height:1000},acceptDownloads:true});
const page=await context.newPage();const errors=[];
page.on('pageerror',e=>errors.push(e.message));
const key='atlas-francais-progress-v1';
const progress=()=>page.evaluate(k=>JSON.parse(localStorage.getItem(k)),key);
async function route(name){await page.goto(base+'#'+name);await page.locator('#main h1').waitFor();}
const routes=['dashboard','daily','clusters','constructions','quiz','listening','oral','atlas','netflix','search','conversation','settings'];
try{
 for(const name of routes){await route(name);assert.ok((await page.locator('#main').innerText()).length>100,name);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Desktop overflow: '+name);}
 await route('dashboard');await fs.mkdir('work/screenshots',{recursive:true});await page.screenshot({path:'work/screenshots/desktop.png',fullPage:true});
 await route('quiz');await page.locator('[name=mode]').selectOption('production');await page.locator('[name=count]').fill('2');await page.getByRole('button',{name:'Begin session',exact:true}).click();
 await page.locator('#typed-answer').fill('Une réponse de test');await page.getByRole('button',{name:'Check reference match'}).click();await page.locator('[data-rating=good]').click();
 await page.getByRole('button',{name:'End session',exact:true}).click();assert.match(await page.locator('.metric').first().innerText(),/1/);assert.equal((await progress()).events.length,1);
 await page.reload();await page.locator('#main h1').waitFor();assert.equal((await progress()).events.length,1);
 await route('settings');const d=page.waitForEvent('download');await page.locator('[data-action=export-progress]').click();const download=await d;const file=await download.path();const saved=JSON.parse(await fs.readFile(file,'utf8'));assert.equal(saved.events.length,1);
 await page.locator('#progress-import').setInputFiles(file);await page.waitForFunction(()=>document.querySelector('#notice').textContent.includes('Imported'));assert.equal((await progress()).events.length,1);
 await route('netflix');await page.locator('[name=series]').fill('Test series');await page.locator('[name=episode]').fill('1');await page.locator('[name=genre]').fill('Drama');await page.locator('[name=minutes]').fill('60');await page.getByRole('button',{name:'Save session',exact:true}).click();assert.equal((await progress()).sessions.length,1);
 const session=(await progress()).sessions[0].id;await page.locator('[name=sessionId]').selectOption(session);await page.locator('[name=french]').fill('Expression de test inédite');await page.locator('[name=meaning]').fill('Test meaning');await page.getByRole('button',{name:'Save discovery',exact:true}).click();assert.equal((await progress()).discoveries.length,1);
 await page.locator('[name=series]').fill('Test series');await page.locator('[name=episode]').fill('2');await page.locator('[name=genre]').fill('Drama');await page.locator('[name=minutes]').fill('60');await page.getByRole('button',{name:'Save session',exact:true}).click();assert.equal((await progress()).sessions.length,2);assert.match(await page.locator('.metric').nth(1).innerText(),/0\.50/);
 await route('search');await page.locator('[data-action=open-sources]').click();await page.locator('#source-results').waitFor();assert.match(await page.locator('#source-results').innerText(),/5482/);await page.locator('#source-filter [name=query]').fill('merde');await page.locator('#source-filter button').click();assert.match(await page.locator('#source-results').innerText(),/merde/i);
 await route('conversation');const cd=page.waitForEvent('download');await page.locator('[data-action=export-conversation]').click();const cp=JSON.parse(await fs.readFile(await (await cd).path(),'utf8'));assert.equal(cp.targets.length,15);assert.ok(cp.targets.every(c=>c.id));
 await route('listening');await page.locator('[name=count]').fill('1');await page.getByRole('button',{name:'Begin session',exact:true}).click();assert.equal(await page.locator('#listen-text').isVisible(),false);await page.locator('[data-action=reveal-text]').click();await page.locator('#typed-answer').fill('Test');await page.getByRole('button',{name:'Check reference match'}).click();await page.locator('[data-rating=good]').click();assert.equal((await progress()).events.at(-1).correct,null);
 await route('oral');await page.locator('[name=count]').fill('1');await page.getByRole('button',{name:'Begin session',exact:true}).click();await page.locator('[data-action=transcribe]').click();assert.match(await page.locator('#notice').innerText(),/checkbox/);await page.locator('[data-action=reveal]').click();await page.locator('[data-rating=hard]').click();assert.equal((await progress()).events.at(-1).skill,'oral');assert.equal((await progress()).events.at(-1).correct,null);
 await route('settings');await page.locator('#theme').click();assert.equal(await page.locator('body').evaluate(e=>e.classList.contains('dark')),true);await page.screenshot({path:'work/screenshots/dark.png',fullPage:true});
 await page.setViewportSize({width:390,height:844});
 for(const name of routes){await route(name);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'Mobile overflow: '+name);}
 await route('dashboard');await page.locator('#theme').click();await page.screenshot({path:'work/screenshots/mobile.png',fullPage:true});await page.locator('#menu').click();assert.equal(await page.locator('#menu').getAttribute('aria-expanded'),'true');await page.locator('#nav a[href="#search"]').click();await page.locator('#filters').waitFor();assert.equal(await page.locator('#menu').getAttribute('aria-expanded'),'false');
 assert.deepEqual(errors,[]);console.log('PASS: 12 routes desktop/mobile, production, early end, persistence, JSON round trip, Netflix zero discoveries, uncensored source search, conversation export, assisted listening, oral consent/manual fallback, themes and mobile navigation.');
}finally{await browser.close();}
