import { chromium, webkit } from 'playwright';
import fs from 'node:fs/promises';
import path from 'node:path';
import assert from 'node:assert/strict';
const engine=process.env.ENGINE||'chromium',width=Number(process.env.WIDTH||390);
const live=process.env.LIVE==='1',origin='https://abreda.com',preview=process.env.PREVIEW||'http://127.0.0.1:8088';
const output=process.env.REPORT_DIR||'/tmp/abreda-mobile-quality';
await fs.mkdir(output,{recursive:true});
const sitemap=await fetch((live?origin:preview)+'/sitemap.xml');
assert.ok(sitemap.ok,'sitemap HTTP '+sitemap.status);
const xml=await sitemap.text(),urls=[...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(x=>x[1]);
assert.ok(urls.length>0);assert.equal(new Set(urls).size,urls.length);
assert.ok(urls.every(u=>new URL(u).origin===origin));
const browser=await ({chromium,webkit}[engine]).launch();
// These forms dispatch a local completion signal. QA never sends analytics.
const completionTools = new Set([
  "aspect-ratio-calculator",
  "business-mileage-log-generator",
  "concrete-volume-calculator",
  "date-column-format-converter",
  "download-storage-calculator",
  "expense-receipt-category-ledger",
  "fabric-length-calculator",
  "gravel-volume-calculator",
  "invoice-tax-breakdown-calculator",
  "meeting-cost-calculator",
  "moving-truck-volume",
  "paint-coverage-calculator",
  "payday-schedule-calendar",
  "print-page-fit-calculator",
  "print-resolution-calculator",
  "recipe-serving-calculator",
  "screen-pixel-density",
  "soil-volume-calculator",
  "tax-filing-document-checklist",
  "tax-settlement-balance-calculator",
  "wallpaper-roll-calculator",
  "water-tank-volume"
]);
async function verifyCompletion(page) {
  const check = await page.evaluate(async () => {
    const form = document.querySelector('#calc,#toolForm');
    const output = document.querySelector('#result,#out');
    let events = 0;
    document.addEventListener('toolbox:complete', () => events++);
    const fields = {first:'2026-12-07', records:'2026-12-07\tSupplies\tStore\t12\t2',
      from:'2', to:'4', items:'Flour,2,g', order:'YMD', dates:'2026-12-07'};
    for (const el of form.elements) {
      if (el.name === 'need0') el.checked = true;
      if (el.name === 'trips') el.value = el.placeholder;
      else if (Object.hasOwn(fields,el.name)) el.value = fields[el.name];
      else if (el.type === 'number' && !el.value) el.value = '10';
    }
    form.requestSubmit();
    await Promise.resolve();
    const success = events === 1 && !!output.textContent;
    const control = form.querySelector('[required]') || form.querySelector('input');
    if (control.type === 'checkbox') control.checked = false;
    else control.value = '';
    control.dispatchEvent(new Event('input', {bubbles:true}));
    const cleared = !output.textContent && !document.querySelector('#download:enabled');
    if (control.required) form.requestSubmit();
    form.reset();
    await Promise.resolve();
    return {success, cleared, events, reset:!output.textContent};
  });
  assert.deepEqual(check,{success:true,cleared:true,events:1,reset:true});
}
const results=[];let cursor=0,screenshots=0;
async function worker(){
 const context=await browser.newContext({viewport:{width,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true,serviceWorkers:'block'});
 await context.route('**/*',async route=>{
   const u=new URL(route.request().url());
   if(/(?:google-analytics|googletagmanager|doubleclick|googlesyndication|supabase)/i.test(u.hostname))return route.abort();
   if(!live&&u.origin===origin){
     try{const response=await route.fetch({url:preview+u.pathname+u.search,timeout:15000});return route.fulfill({response})}catch{return route.abort()}
   }
   if(!live&&route.request().resourceType()==='image'&&u.origin!==origin)return route.abort();
   return route.continue();
 });
 for(;;){
   const url=urls[cursor++];if(!url)break;
   const page=await context.newPage(),row={url,engine,width,errors:[],warnings:[],scope:'mobile page structure and selected functional smoke only'};
   results.push(row);
   page.on('pageerror',e=>row.errors.push('JS: '+e.message.slice(0,300)));
   page.on('response',r=>{if(r.status()>=400&&new URL(r.url()).origin===origin&&['script','stylesheet'].includes(r.request().resourceType()))row.errors.push('asset HTTP '+r.status()+' '+new URL(r.url()).pathname)});
   try{
     const response=await page.goto(url+'?tb_test=1',{waitUntil:'domcontentloaded',timeout:25000});
     row.status=response?.status();if(row.status!==200)row.errors.push('HTTP '+row.status);
     await page.evaluate(()=>Promise.race([document.fonts?.ready,new Promise(r=>setTimeout(r,1500))])).catch(()=>{});
     const data=await page.evaluate(()=>{
       const visible=e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.visibility!=='hidden'&&s.display!=='none'};
       const controls=[...document.querySelectorAll('button, input:not([type=hidden]), select, textarea, [role=button]')].filter(visible);
       const describe=e=>({tag:e.tagName,id:e.id||'',text:(e.getAttribute('aria-label')||e.textContent||e.name||e.type||'').trim().slice(0,80)});
       const small=controls.filter(e=>{if(e.matches('input[type=checkbox], input[type=radio]')&&e.labels?.length)return false;const r=e.getBoundingClientRect();return r.width<24||r.height<24}).map(describe);
       const unnamed=controls.filter(e=>!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')&&!e.labels?.length&&!e.closest('label')&&!((e.matches('button,[role=button]'))&&e.textContent.trim())&&!((e.matches('input[type=button],input[type=submit],input[type=reset]'))&&e.value)).map(describe);
       const overflowing=[...document.querySelectorAll('main *, article *, body > *')].filter(e=>{if(!visible(e)||e.closest('svg'))return false;const r=e.getBoundingClientRect();return r.right>innerWidth+3||r.left< -3}).slice(0,12).map(describe);
       return {viewport:innerWidth,scrollWidth:document.documentElement.scrollWidth,canonical:document.querySelector('link[rel=canonical]')?.href,lang:document.documentElement.lang,viewportMeta:document.querySelector('meta[name=viewport]')?.content,h1:document.querySelectorAll('h1').length,controlCount:controls.length,small,unnamed,overflowing};
     });
     Object.assign(row,data);
     if(data.scrollWidth>width+3||data.viewport>width+3)row.errors.push('page horizontal overflow: '+data.scrollWidth+'px at '+width+'px');
     if(data.canonical!==url)row.errors.push('canonical mismatch');
     if(!data.viewportMeta)row.errors.push('missing viewport');
     if(data.h1!==1)row.warnings.push('H1 count review');
     if(data.small.length)row.warnings.push('small controls: spacing exceptions require manual review');
     if(data.unnamed.length)row.warnings.push('potentially unnamed controls: accessible names require manual review');
     const u=new URL(url),slug=u.pathname.split('/').filter(Boolean).at(-1);
     if(/\/tools\/[^/]+\/$/.test(u.pathname)){
       const en=u.pathname.startsWith('/en/');
       assert.equal(await page.locator('nav.ab-nav a').first().getAttribute('href'),origin+(en?'/en/':'/'));
       if(completionTools.has(slug)){
         await verifyCompletion(page);row.functional='pass';
       }else if(['csv-column-extractor','csv-empty-row-remover','srt-sdh-cleaner','vtt-cleaner','jsonl-validator'].includes(slug)){
         const source=page.locator('#source'), run=page.locator('#run');
         await run.click();
         assert.match(await page.locator('#status').innerText(),en?/Error:/:/오류:/);
         assert.ok(await page.locator('#download').isDisabled());
         const sample=slug.startsWith('csv')?'a,b\n,\n1,2':slug==='jsonl-validator'?'{"a":1}':slug==='vtt-cleaner'?'WEBVTT\n\n00:00:00.000 --> 00:00:01.000\nHello':'1\n00:00:00,000 --> 00:00:01,000\nHello';
         await source.fill(sample);await run.click();
         assert.ok(await page.locator('#output').inputValue());
         assert.ok(await page.locator('#download').isEnabled());
         if(slug==='csv-column-extractor')await page.locator('#columns input').first().uncheck();
         else await source.fill('');
         assert.ok(await page.locator('#download').isDisabled());
         assert.equal(await page.locator('#output').inputValue(),'');
         row.functional='pass';
       }else if(slug==='spreadsheet-keyed-row-compare'){
         await page.locator('#before').fill('id\tname\n1\tA');
         await page.locator('#after').fill('id\tname\n1\tB');
         await page.locator('#toolForm button[type=submit]').click();
         assert.ok(await page.locator('#out').innerText());
         await page.locator('#after').fill('');
         assert.equal(await page.locator('#out').innerText(),'');
         row.functional='pass';
       }else if(slug==='url-component-codec'){
         await page.locator('#qualityExample').click();await page.locator('#encodeAction').click();
         assert.equal(await page.locator('#result').textContent(),'%ED%95%9C%EA%B8%80%20a%2Bb%26c');await page.locator('#useResult').click();await page.locator('#decodeAction').click();assert.equal(await page.locator('#result').textContent(),'한글 a+b&c');
         await page.locator('#src').fill('%ZZ');await page.locator('#decodeAction').click();assert.ok(await page.locator('#copy').isDisabled());row.functional='pass';
       }else if(slug==='business-days-calculator'){
         await page.locator('#qualityExample').click();await page.locator('#toolForm button[type=submit]').click();assert.match(await page.locator('#out').innerText(),/(영업일|Business days): 4/);row.functional='pass';
       }else if(slug==='reading-time-calculator'){
         await page.locator('#qualityExample').click();await page.locator('#calc button').first().click();assert.match(await page.locator('#result').innerText(),/2(?:시간| h) 30(?:분| min)/);
         await page.locator('#calc [name=a]').fill('-1');
         await page.locator('#calc button').first().click();
         assert.match(await page.locator('.ab-error').innerText(),en?/Minimum/:/최솟값/);
         await page.locator('#calc [name=b]').fill('');assert.equal(await page.locator('#result').innerText(),'');row.functional='pass';
       }else row.functional='not exercised: requires tool-specific fixture';
     }
   }catch(e){row.errors.push(String(e).slice(0,500));if(!row.functional)row.functional='not completed'}
   if(row.errors.length&&screenshots<30){const name=engine+'-'+width+'-'+screenshots+++'.png';try{await page.screenshot({path:path.join(output,name),timeout:5000});row.screenshot=name}catch{}}
   if(row.errors.length)console.log('MOBILE_FAIL',JSON.stringify({url,engine,width,errors:row.errors,overflowing:row.overflowing}));
   await page.close();
 }
 await context.close();
}
try{await Promise.all(Array.from({length:4},worker))}finally{await browser.close()}
const summary={mode:live?'live':'preview',engine,width,expected:urls.length,visited:results.length,failed:results.filter(x=>x.errors.length).length,warnings:results.filter(x=>x.warnings.length).length,overflow:results.filter(x=>x.errors.some(e=>e.startsWith('page horizontal overflow'))).length,jsErrors:results.filter(x=>x.errors.some(e=>e.startsWith('JS:'))).length,functionalPassed:results.filter(x=>x.functional==='pass').length};
await fs.writeFile(path.join(output,'report.json'),JSON.stringify({summary,results},null,2));
console.log('ABREDA_MOBILE_SUMMARY',JSON.stringify(summary));
if(summary.visited!==summary.expected||summary.failed)process.exitCode=1;
