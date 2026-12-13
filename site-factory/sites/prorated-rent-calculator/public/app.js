'use strict';
function compute(v,lang='en'){
 const t=(ko,en)=>lang==='ko'?ko:en,scale=lang==='ko'?1:100;
 const input=String(v.amount??'').trim();
 const pattern=lang==='ko'?/^\d{1,9}$/:/^\d{1,9}(?:\.\d{1,2})?$/;
 if(!pattern.test(input)||Number(input)>999999999)throw Error('amount');
 const [whole,fraction='']=input.split('.');
 const units=Number(whole)*scale+(scale===100?Number(fraction.padEnd(2,'0')):0);
 const date=s=>{if(typeof s!=='string'||!/^\d{4}-\d{2}-\d{2}$/.test(s)||s<'1900-01-01')throw Error('date');const d=new Date(s+'T00:00:00Z');if(!Number.isFinite(+d)||d.toISOString().slice(0,10)!==s)throw Error('date');return d};
 const start=date(v.start),end=date(v.end);
 if(start>end||v.start.slice(0,7)!==v.end.slice(0,7))throw Error('range');
 if(!['actual','fixed30'].includes(v.basis))throw Error('basis');
 const year=start.getUTCFullYear(),month=start.getUTCMonth();
 const monthDays=new Date(Date.UTC(year,month+1,0)).getUTCDate();
 const days=end.getUTCDate()-start.getUTCDate()+1;
 const divisor=v.basis==='fixed30'?30:monthDays;
 const full=days===monthDays;
 const prorated=full?units:Math.floor((2*units*days+divisor)/(2*divisor));
 const currency=new Intl.NumberFormat(lang==='ko'?'ko-KR':'en-US',{style:'currency',currency:lang==='ko'?'KRW':'USD',maximumFractionDigits:lang==='ko'?0:2,minimumFractionDigits:lang==='ko'?0:2});
 return [[t('월 전체 일수','Calendar days in month'),monthDays],[t('임대료 발생 일수','Chargeable days'),days],[t('계산 기준 일수','Selected day-count basis'),divisor],[t('계산된 월세','Prorated rent'),currency.format(prorated/scale)],[t('적용 방식','Calculation method'),full?t('한 달 전체 월세','Full calendar month'):t('월세 × 발생 일수 ÷ 기준 일수','Monthly rent × chargeable days ÷ selected basis')]];
}
if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
 const lang=document.documentElement.lang==='ko'?'ko':'en',ko=lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status');
 form.addEventListener('submit',e=>{e.preventDefault();out.textContent='';status.textContent='';try{out.textContent=compute(Object.fromEntries(new FormData(form)),lang).map(([k,v])=>k+': '+v).join('\n');status.textContent=ko?'계산했습니다. 계약서 기준과 대조하세요.':'Calculated. Compare with your lease.';document.dispatchEvent(new Event('toolbox:complete'));}catch{status.textContent=ko?'금액, 날짜, 같은 달의 기간 및 계산 기준을 확인하세요.':'Check the amount, dates, same-month range and proration basis.'}});
 form.addEventListener('input',()=>{out.textContent='';status.textContent=''});
form.addEventListener('reset',()=>{out.textContent='';status.textContent=''});
 document.getElementById('copy').addEventListener('click',async()=>{try{if(!out.textContent)throw Error();await navigator.clipboard.writeText(out.textContent);status.textContent=ko?'복사했습니다.':'Copied.'}catch{status.textContent=ko?'계산 결과를 선택해 직접 복사하세요.':'Select and copy the result manually.'}});
}
