'use strict';
function compute(v){
 const n=(s,min=0,max=10000)=>{if(s==null||String(s).trim()===''||!Number.isFinite(Number(s))||Number(s)<min||Number(s)>max)throw Error('range');return Number(s)};
 const u=v.unit==='in'?25.4:v.unit==='mm'?1:0;if(!u)throw Error('unit');
 const sw=n(v.width,0.01)*u,sh=n(v.height,0.01)*u;
 const sizes={a4:[210,297],a3:[297,420],letter:[215.9,279.4],legal:[215.9,355.6]};
 if(!Object.hasOwn(sizes,v.paper))throw Error('paper');
 let [pw,ph]=sizes[v.paper];if(v.orientation==='landscape')[pw,ph]=[ph,pw];else if(v.orientation!=='portrait')throw Error('orientation');
 const w=pw-(n(v.left)+n(v.right))*u,h=ph-(n(v.top)+n(v.bottom))*u;if(w<=0||h<=0)throw Error('margins');
 const max=Math.min(w/sw,h/sh)*100,scale=Math.floor((v.enlarge==='yes'?max:Math.min(100,max))*100+1e-9)/100;
 return {fits:sw<=w+1e-9&&sh<=h+1e-9,scale,w:w/u,h:h/u,ow:sw*scale/100/u,oh:sh*scale/100/u};
}
if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
 const ko=document.documentElement.lang==='ko',f=document.getElementById('toolForm'),out=document.getElementById('out'),s=document.getElementById('status'),fmt=x=>new Intl.NumberFormat(ko?'ko-KR':'en-US',{maximumFractionDigits:3}).format(x);
 f.addEventListener('submit',e=>{e.preventDefault();out.textContent='';s.textContent='';try{const r=compute(Object.fromEntries(new FormData(f)));out.textContent=[r.fits?(ko?'100% 크기로 배치 가능':'Fits at 100%'):(ko?'축소 필요':'Reduction required'),(ko?'권장 배율: ':'Scale: ')+fmt(r.scale)+'%',(ko?'사용 가능 영역: ':'Available area: ')+fmt(r.w)+' × '+fmt(r.h),(ko?'배율 적용 크기: ':'Scaled size: ')+fmt(r.ow)+' × '+fmt(r.oh)].join('\n');s.textContent=ko?'입력한 여백 기준입니다. 시험 인쇄를 확인하세요.':'Calculated using your margins. Verify with a test print.';document.dispatchEvent(new Event('toolbox:complete'));}catch{s.textContent=ko?'용지와 여백 및 입력 숫자를 확인하세요.':'Check dimensions, paper and margins.';}});
 f.addEventListener('input',()=>{out.textContent='';s.textContent=''});
f.addEventListener('reset',()=>{out.textContent='';s.textContent=''});
}
