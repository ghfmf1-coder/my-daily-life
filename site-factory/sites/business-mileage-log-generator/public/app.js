'use strict';
function compute(v,lang='en'){
 const ko=lang==='ko',unit=v.unit;if(!['km','mi'].includes(unit))throw Error('unit');
 const s=String(v.trips||'');if(s.length>300000)throw Error('maximum 300,000 characters');
 const raw=s.replace(/\r\n?/g,'\n').split('\n').filter(x=>x.trim());if(!raw.length||raw.length>3000)throw Error('1–3000 trips');
 const hundred=s=>{if(!/^\d{1,8}(?:\.\d{1,2})?$/.test(s))throw Error('odometer');const [a,b='']=s.split('.');return Number(a)*100+Number(b.padEnd(2,'0'))};
 const quote=x=>'"'+String(x).replace(/^[\s\uFEFF]*[=+@-]/,m=>"'"+m).replace(/"/g,'""')+'"';
 const data=[],sum={business:0,commute:0,personal:0};let previous=null;
 for(let i=0;i<raw.length;i++){try{const p=raw[i].split('\t');if(p.length!==6)throw Error();const [date,start,end,kind,dest,purpose]=p.map(x=>x.trim());
 if(!/^\d{4}-\d{2}-\d{2}$/.test(date)||date<'1900-01-01')throw Error();const dt=new Date(date+'T00:00:00Z');if(!Number.isFinite(+dt)||dt.toISOString().slice(0,10)!==date)throw Error();
 const a=hundred(start),b=hundred(end);if(b<a||!Object.hasOwn(sum,kind)||!dest||!purpose||previous&&(date<previous.date||a<previous.end))throw Error();
 const distance=b-a;sum[kind]+=distance;data.push([date,start,end,kind,dest,purpose,(distance/100).toFixed(2),unit]);previous={date,end:b};
 }catch{throw Error((ko?'입력 형식 또는 주행기록 순서 오류: ':'Invalid input or odometer order: ')+(i+1))}}
 const total=Object.values(sum).reduce((a,b)=>a+b,0);
 return {text:[(ko?'기록 건수: ':'Trips: ')+data.length,(ko?'업무: ':'Business: ')+(sum.business/100).toFixed(2)+' '+unit,(ko?'출퇴근: ':'Commuting: ')+(sum.commute/100).toFixed(2)+' '+unit,(ko?'개인: ':'Personal: ')+(sum.personal/100).toFixed(2)+' '+unit,(ko?'입력 기록 합계: ':'Logged distance: ')+(total/100).toFixed(2)+' '+unit].join('\n'),csv:'\ufeff'+[['date','start_odometer','end_odometer','category','destination','purpose','distance','unit'],...data].map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n',sum};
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
