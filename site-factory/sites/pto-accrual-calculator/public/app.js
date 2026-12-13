'use strict';
function compute(v,lang='en'){
 const ko=lang==='ko',t=(a,b)=>ko?a:b;
 const hundredths=(s,max=100000)=>{s=String(s??'');if(!/^\d{1,6}(?:\.\d{1,2})?$/.test(s)||Number(s)>max)throw Error('number');let [a,b='']=s.split('.');return Number(a)*100+Number(b.padEnd(2,'0'));};
 const periods=String(v.periods??'');if(!/^\d{1,4}$/.test(periods)||Number(periods)>1000)throw Error('periods');
 const opening=hundredths(v.opening),rate=hundredths(v.rate),used=hundredths(v.used),perDay=hundredths(v.perDay,24);
 if(!perDay)throw Error('hours per day');
 const accrued=rate*Number(periods);
 let available=opening+accrued,discarded=0;
 const raw=String(v.cap??'').trim();
 if(raw!==''){const cap=hundredths(raw);discarded=Math.max(0,available-cap);available=Math.min(available,cap);}
 const remaining=available-used;
 return [[t('기간 중 추가 적립 시간','Accrued hours'),accrued/100],[t('입력한 한도로 제외된 시간','Hours above the entered cap'),discarded/100],[t('사용 전 시간','Hours before planned leave'),available/100],[t('최종 잔여 시간','Remaining hours'),remaining/100],[t('환산 일수','Equivalent workdays'),Math.round(remaining/perDay*100)/100]];
}
if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
 const ko=document.documentElement.lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status');
 form.addEventListener('submit',e=>{e.preventDefault();out.textContent='';status.textContent='';try{let rows=compute(Object.fromEntries(new FormData(form)),ko?'ko':'en');out.textContent=rows.map(([k,x])=>k+': '+new Intl.NumberFormat(ko?'ko-KR':'en-US',{maximumFractionDigits:2}).format(x)).join('\n');status.textContent=rows[3][1]<0?(ko?'잔여 시간이 부족합니다. 회사 규정을 확인하세요.':'Negative balance: verify the employer policy.'):(ko?'계산 완료. 공식 휴가대장과 대조하세요.':'Calculated. Reconcile against the official leave ledger.');document.dispatchEvent(new Event('toolbox:complete'));}catch{status.textContent=ko?'필수 항목과 숫자 범위를 확인하세요.':'Check required fields and numeric ranges.';}});
 form.addEventListener('input',()=>{out.textContent='';status.textContent=''});
form.addEventListener('reset',()=>{out.textContent='';status.textContent=''});
}
