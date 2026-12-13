'use strict';
function compute(v,lang='en'){
 const ko=lang==='ko',s=String(v.utc||'');
 if(!/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/.test(s)||s<'1900-01-01T00:00')throw Error('UTC date/time');
 const date=new Date(s+':00Z');if(!Number.isFinite(+date)||date.toISOString().slice(0,16)!==s)throw Error('UTC date/time');
 const zones=[['Asia/Seoul','Seoul'],['America/New_York','New York'],['America/Chicago','Chicago'],['America/Denver','Denver'],['America/Los_Angeles','Los Angeles'],['America/Phoenix','Phoenix'],['Pacific/Honolulu','Honolulu'],['Europe/London','London'],['Europe/Paris','Paris'],['Asia/Singapore','Singapore'],['Asia/Tokyo','Tokyo']];
 const lines=zones.map(([tz,label])=>label+' ('+tz+'): '+new Intl.DateTimeFormat(ko?'ko-KR':'en-US',{timeZone:tz,year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',hourCycle:'h23',timeZoneName:'shortOffset'}).format(date));
 return {text:['UTC: '+s.replace('T',' ')+' Z',...lines].join('\n')};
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
