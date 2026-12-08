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
       if(slug==='url-component-codec'){
         await page.locator('#qualityExample').click();await page.locator('#encodeAction').click();
         assert.equal(await page.locator('#result').textContent(),'%ED%95%9C%EA%B8%80%20a%2Bb%26c');await page.locator('#useResult').click();await page.locator('#decodeAction').click();assert.equal(await page.locator('#result').textContent(),'한글 a+b&c');
         await page.locator('#src').fill('%ZZ');await page.locator('#decodeAction').click();assert.ok(await page.locator('#copy').isDisabled());row.functional='pass';
       }else if(slug==='business-days-calculator'){
         await page.locator('#qualityExample').click();await page.locator('#toolForm button[type=submit]').click();assert.match(await page.locator('#out').innerText(),/(영업일|Business days): 4/);row.functional='pass';
       }else if(slug==='reading-time-calculator'){
         await page.locator('#qualityExample').click();await page.locator('#calc button').first().click();assert.match(await page.locator('#result').innerText(),/2(?:시간| h) 30(?:분| min)/);row.functional='pass';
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
