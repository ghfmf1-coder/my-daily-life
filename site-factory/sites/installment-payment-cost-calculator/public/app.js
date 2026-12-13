'use strict';
function compute(v,lang='en'){
 const ko=lang==='ko',scale=ko?1:100;
 const money=s=>{s=String(s??'');if(!(ko?/^\d{1,8}$/:/^\d{1,8}(?:\.\d{1,2})?$/).test(s))throw Error('amount');const [a,b='']=s.split('.');return Number(a)*scale+(ko?0:Number(b.padEnd(2,'0')))};
 const n=Number(v.count),amount=money(v.amount),upfront=money(v.upfront),fee=money(v.fee);
 const rate=String(v.rate??'');if(!/^\d{1,2}(?:\.\d{1,2})?$/.test(rate)||+rate>60||!Number.isInteger(n)||n<1||n>60||upfront>amount||!['balance','fixed'].includes(v.mode))throw Error('terms');
 const r=Math.round(+rate*100),net=amount-upfront,base=Math.floor(net/n),rem=net%n;
 let left=net,fees=0;const fmt=new Intl.NumberFormat(ko?'ko-KR':'en-US',{style:'currency',currency:ko?'KRW':'USD',maximumFractionDigits:ko?0:2});
 const m=x=>fmt.format(x/scale),lines=[];
 for(let i=0;i<n;i++){const principal=base+(i<rem?1:0),f=v.mode==='balance'?Math.floor((2*left*r+120000)/240000):fee;fees+=f;left-=principal;lines.push((i+1)+': '+m(principal+f)+' | '+(ko?'원금 ':'principal ')+m(principal)+' | '+(ko?'수수료 ':'fee ')+m(f));}
 return {text:[(ko?'선납액: ':'Upfront: ')+m(upfront),(ko?'총 수수료: ':'Total fees: ')+m(fees),(ko?'총 지출: ':'Total outlay: ')+m(amount+fees),...lines].join('\n'),fees,total:amount+fees};
}

if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
 const ko=document.documentElement.lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status'),dl=document.getElementById('download');let csv='';
 function clear(){csv='';out.textContent='';status.textContent='';if(dl)dl.disabled=true}
 form.addEventListener('submit',e=>{e.preventDefault();clear();try{const r=compute(Object.fromEntries(new FormData(form)),ko?'ko':'en');out.textContent=r.text;csv=r.csv||'';if(dl)dl.disabled=!csv;status.textContent=ko?'처리 완료. 원본 및 조건과 대조하세요.':'Done. Check the output against your source and policy.';document.dispatchEvent(new Event('toolbox:complete'));}catch(err){status.textContent=(ko?'처리 실패: ':'Unable to process: ')+err.message;}});
 form.addEventListener('input',clear);
form.addEventListener('reset',clear);
 document.getElementById('copy').addEventListener('click',async()=>{try{if(!out.textContent)throw Error();await navigator.clipboard.writeText(out.textContent);status.textContent=ko?'복사했습니다.':'Copied.'}catch{status.textContent=ko?'결과를 직접 선택해 복사하세요.':'Select and copy the result manually.'}});
 if(dl)dl.addEventListener('click',()=>{if(!csv)return;const u=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));const a=document.createElement('a');a.href=u;a.download='abreda-result.csv';a.click();setTimeout(()=>URL.revokeObjectURL(u),1000)});
}
