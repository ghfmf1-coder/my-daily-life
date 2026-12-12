'use strict';
function compute(v,lang='en'){
const ko=lang==='ko',scale=ko?1:100;
const money=s=>{s=String(s??'');if(!(ko?/^\d{1,9}$/:/^\d{1,9}(?:\.\d{1,2})?$/).test(s))throw Error('amount');let[a,b='']=s.split('.');return BigInt(a)*BigInt(scale)+BigInt(ko?0:Number(b.padEnd(2,'0')))};
const s=String(v.rate??'');if(!/^\d{1,2}(?:\.\d{1,4})?$/.test(s)||+s>50)throw Error('rate');let [a,b='']=s.split('.');const rate=BigInt(a)*10000n+BigInt(b.padEnd(4,'0'));const den=1000000n;
const amount=money(v.amount),exempt=money(v.exempt);if(!['add','included'].includes(v.mode))throw Error('mode');
const round=(n,d)=>(2n*n+d)/(2n*d);
const tax=v.mode==='add'?round(amount*rate,den):round(amount*rate,den+rate);
const net=v.mode==='add'?amount:amount-tax,total=net+tax+exempt;
const fmt=new Intl.NumberFormat(ko?'ko-KR':'en-US',{style:'currency',currency:ko?'KRW':'USD',maximumFractionDigits:ko?0:2});
const m=n=>fmt.format(Number(n)/scale);
return {text:[(ko?'과세 공급가액: ':'Taxable subtotal: ')+m(net),(ko?'세액: ':'Tax: ')+m(tax),(ko?'비과세 별도 금액: ':'Separately entered nontaxable amount: ')+m(exempt),(ko?'합계: ':'Total: ')+m(total)].join('\n'),tax:Number(tax),total:Number(total)};
}

if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
const ko=document.documentElement.lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status');
form.addEventListener('submit',e=>{e.preventDefault();out.textContent='';status.textContent='';try{out.textContent=compute(Object.fromEntries(new FormData(form)),ko?'ko':'en').text;status.textContent=ko?'처리 완료. 입력 기준과 대조하세요.':'Calculated. Verify against your source records.';document.dispatchEvent(new Event('toolbox:complete'));}catch(e){status.textContent=(ko?'처리 실패: ':'Unable to process: ')+e.message}});
form.addEventListener('input',()=>{out.textContent='';status.textContent=''});
form.addEventListener('reset',()=>{out.textContent='';status.textContent=''});
}
