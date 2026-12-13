const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync('site-factory/scripts/ga4-consent.js','utf8');
function setup({pathname='/tools/jsonl-validator/',choice=null,webdriver=false,search='',hash='',dnt='0'}={}){
 const scripts=[],elements=[],listeners={},stored=new Map(choice?[['toolbox-ga4-consent-v1',choice]]:[]);
 const element=()=>({style:{},dataset:{},children:[],append(...xs){this.children.push(...xs)},setAttribute(){},hidden:false});
 const ctx={URL,URLSearchParams,Date,location:{origin:'https://abreda.com',pathname,search,hash},navigator:{webdriver,doNotTrack:dnt},localStorage:{getItem:k=>stored.get(k)||null,setItem:(k,v)=>stored.set(k,v)},document:{currentScript:{dataset:{measurementId:'G-TESTONLY01',pageTitle:'Static tool'}},documentElement:{lang:'ko',setAttribute:(k,v)=>stored.set(k,v)},readyState:'complete',referrer:'https://example.org/?password=SECRET',createElement:()=>element(),head:{append:s=>scripts.push(s)},body:{append:(...xs)=>elements.push(...xs)},addEventListener:(k,f)=>listeners[k]=f}};ctx.addEventListener=(k,f,o)=>{listeners[k]=f;listeners[k+':capture']=o?.capture};ctx.history={state:{preserve:true},replaceState:(state,title,url)=>{stored.set('normalizedURL',url)}};ctx.window=ctx;vm.createContext(ctx);vm.runInContext(code,ctx);return {ctx,scripts,elements,listeners};
}
let x=setup();assert.equal(x.scripts.length,0);assert.equal(x.ctx.dataLayer,undefined);
x.elements[0].children.find(b=>b.textContent==='허용').onclick();assert.equal(x.scripts.length,1);
assert(!JSON.stringify(x.ctx.dataLayer).includes('SECRET'));assert(!JSON.stringify(x.ctx.dataLayer).includes('PRIVATE'));
assert.equal(x.ctx.dataLayer.filter(v=>v[0]==='event'&&v[1]==='page_view').length,1);
x.elements[0].children.find(b=>b.textContent==='거부').onclick();assert.equal(x.ctx['ga-disable-G-TESTONLY01'],true);
x.elements[0].children.find(b=>b.textContent==='허용').onclick();assert.equal(x.scripts.length,1);assert.equal(x.ctx.dataLayer.filter(v=>v[1]==='page_view').length,1);
const normal=setup({choice:'granted',search:'?utm_source=x&token=SECRET&q=PRIVATE',hash:'#PRIVATE'});assert.equal(normal.scripts.length,1);assert(!JSON.stringify(normal.ctx.dataLayer).includes('SECRET'));assert(!JSON.stringify(normal.ctx.dataLayer).includes('PRIVATE'));assert.equal(normal.ctx.dataLayer.filter(v=>v[0]==='event'&&v[1]==='page_view').length,1);normal.listeners['toolbox:complete']();assert.equal(normal.ctx.dataLayer.filter(v=>v[1]==='tool_complete').length,1);assert.equal(normal.listeners['toolbox:complete:capture'],true);assert.equal(setup({choice:'denied'}).scripts.length,0);assert.equal(setup({choice:'granted',webdriver:true}).scripts.length,0);assert.equal(setup({choice:'granted',search:'?tb_test=1'}).scripts.length,0);assert.equal(setup({choice:'granted',dnt:'1'}).scripts.length,0);
const debug=setup({choice:'granted',webdriver:true,search:'?tb_debug=1'});assert.equal(debug.scripts.length,1);assert(debug.ctx.dataLayer.some(v=>v[0]==='set'&&v[1]?.debug_mode===true));
console.log('PASS: consent before collection, no query/referrer secrets, one pageview, opt-out/reactivation, QA/automation/DNT excluded');

const blocked=setup({choice:'denied'});blocked.listeners['toolbox:complete']();assert.equal(blocked.ctx.dataLayer,undefined);

assert.equal(debug.ctx.dataLayer[0][0],'set');assert.equal(debug.ctx.dataLayer[0][1].send_page_view,false);assert.equal(debug.ctx.dataLayer[0][1].search_term,'[redacted]');

assert.equal(normal.ctx.history.state.preserve,true);assert(!normal.ctx.localStorage.getItem('normalizedURL').includes('q='));assert(normal.ctx.localStorage.getItem('normalizedURL').includes('#PRIVATE'));assert(normal.ctx.localStorage.getItem('normalizedURL').includes('utm_source=x'));

const shared=setup();
const change=newValue=>shared.listeners.storage({storageArea:shared.ctx.localStorage,key:'toolbox-ga4-consent-v1',newValue});
change('granted');change('granted');
assert.equal(shared.scripts.length,1);
assert.equal(shared.ctx.dataLayer.filter(v=>v[1]==='page_view').length,1);
change('denied');shared.listeners['toolbox:complete']();
assert.equal(shared.ctx['ga-disable-G-TESTONLY01'],true);
assert.equal(shared.ctx.dataLayer.filter(v=>v[1]==='tool_complete').length,0);
change(null);assert.equal(shared.elements[0].hidden,false);

const journey=setup({choice:'granted'});
const interaction={isTrusted:true,target:{closest:selector=>selector.includes('nav')?null:{}}};
journey.listeners.input({...interaction,isTrusted:false});
assert.equal(journey.ctx.dataLayer.filter(r=>r[1]==='tool_start').length,0);
journey.listeners.input(interaction);
journey.listeners.submit(interaction);
assert.equal(journey.ctx.dataLayer.filter(r=>r[1]==='tool_start').length,1);
blocked.listeners.input(interaction);
assert.equal(blocked.ctx.dataLayer,undefined);
const guide=setup({choice:'granted',pathname:'/en/blog/guide/'});
const clickLink=url=>guide.listeners.click({isTrusted:true,target:{closest:()=>new URL(url)}});
clickLink('https://other.example/tools/one/');
clickLink('https://abreda.com/en/blog/other/');
clickLink('https://abreda.com/en/tools/one/?private=SECRET');
assert.equal(guide.ctx.dataLayer.filter(r=>r[1]==='guide_tool_click').length,1);
assert(!JSON.stringify(guide.ctx.dataLayer).includes('SECRET'));
