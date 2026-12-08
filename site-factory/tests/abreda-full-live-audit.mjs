import {chromium} from 'playwright';
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
const base='https://abreda.com';
const xml=await (await fetch(base+'/sitemap.xml')).text();
const urls=[...xml.matchAll(/<loc>([^<]+)<\/loc>/g)].map(x=>x[1]);
if(!urls.length||new Set(urls).size!==urls.length)throw Error('Empty or duplicate sitemap');
const browser=await chromium.launch();
const results=[], images=new Map(), links=new Map();
let cursor=0;
async function worker(){
 const context=await browser.newContext({viewport:{width:390,height:844},deviceScaleFactor:2,isMobile:true,hasTouch:true});
 const page=await context.newPage();
 for(;;){
 const url=urls[cursor++];if(!url)break;
 const row={url,errors:[]};results.push(row);
 try{
 const response=await page.goto(url+'?tb_test=1',{waitUntil:'domcontentloaded',timeout:30000});
 row.status=response?.status();if(row.status!==200)row.errors.push('HTTP '+row.status);
 const data=await page.evaluate(()=>({canonical:document.querySelector('link[rel=canonical]')?.href,title:document.title,description:document.querySelector('meta[name=description]')?.content,overflow:document.documentElement.scrollWidth>innerWidth+3,links:[...document.querySelectorAll('a[href]')].map(a=>a.href),photos:[...document.querySelectorAll('article figure.hero img,article figure.article-photo img')].map(i=>({src:i.src,alt:i.alt})),h1:document.querySelectorAll('h1').length,nav:performance.getEntriesByType('navigation')[0]?.toJSON()}));
 row.canonical=data.canonical;row.title=data.title;row.description=data.description;row.h1=data.h1;row.photos=data.photos;row.timing=data.nav;
 if(data.canonical!==url)row.errors.push('canonical mismatch');
 if(!data.title||!data.description||data.h1!==1)row.errors.push('metadata or H1');
 if(data.overflow)row.errors.push('mobile overflow');
 for(const raw of data.links){try{const u=new URL(raw);if(u.origin!==base||u.search)continue;u.hash='';if(!links.has(u.href))links.set(u.href,new Set());links.get(u.href).add(url)}catch{}}
 for(const p of data.photos){if(!p.alt)row.errors.push('missing photo ALT');const id=p.src.split('?')[0];if(!images.has(id))images.set(id,[]);images.get(id).push(url)}
 // Photos are optional when they add no explanatory value. Inspect actual images, not a fixed quota.
 }catch(e){row.errors.push(String(e))}
 }
 await context.close();
}
await Promise.all(Array.from({length:5},worker));await browser.close();
const broken=[],imageResults=[];
async function pool(items,fn){let n=0;await Promise.all(Array.from({length:8},async()=>{for(;;){const item=items[n++];if(!item)break;await fn(item)}}))}
await pool([...links],async([url,owners])=>{try{const r=await fetch(url,{signal:AbortSignal.timeout(20000)});await r.body?.cancel();if(!r.ok)broken.push({url,status:r.status,owners:[...owners]})}catch(e){broken.push({url,error:String(e),owners:[...owners]})}});
await pool([...images],async([id,owners])=>{try{const r=await fetch(id+'?auto=format&fit=crop&w=320&q=76',{signal:AbortSignal.timeout(20000)});if(!r.ok)throw Error('HTTP '+r.status);const bytes=Buffer.from(await r.arrayBuffer());imageResults.push({id,owners,sha256:crypto.createHash('sha256').update(bytes).digest('hex'),bytes:bytes.length})}catch(e){imageResults.push({id,owners,error:String(e)})}});
const duplicateIds=[...images].filter(([id,owners])=>new Set(owners.map(u=>new URL(u).pathname.replace(/^\/en\//,'/'))).size>1).map(([id,owners])=>({id,owners}));
const hashes=new Map();for(const i of imageResults){if(!i.sha256)continue;if(!hashes.has(i.sha256))hashes.set(i.sha256,[]);hashes.get(i.sha256).push(i.id)}
const duplicateBytes=[...hashes.values()].filter(a=>a.length>1);
const report={checkedAt:new Date().toISOString(),urls:urls.length,results,broken,duplicateIds,duplicateBytes,imageResults};
await fs.writeFile('/tmp/abreda-full-audit.json',JSON.stringify(report,null,2));
console.log('ABREDA_AUDIT_SUMMARY',JSON.stringify({urls:urls.length,failed:results.filter(r=>r.errors.length).length,broken:broken.length,duplicateIds:duplicateIds.length,duplicateBytes:duplicateBytes.length,imageFailures:imageResults.filter(x=>x.error).length}));
for(const r of results.filter(r=>r.errors.length))console.log('PAGE_FAIL',JSON.stringify({url:r.url,errors:r.errors}));
if(results.some(r=>r.errors.length)||broken.length||duplicateIds.length||duplicateBytes.length||imageResults.some(x=>x.error))process.exitCode=1;
