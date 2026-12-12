'use strict';
function compute(v,lang='en'){
 const ko=lang==='ko',order=v.order,target=v.target;
 if(!['YMD','MDY','DMY'].includes(order)||!['YMD','MDY','DMY'].includes(target))throw Error('date format');
 const text=String(v.dates||'');if(!text.trim())throw Error(ko?'날짜를 입력하세요.':'Enter at least one date.');if(text.length>500000)throw Error('maximum 500,000 characters');
 const rows=text.replace(/\r\n?/g,'\n').split('\n');if(rows.length>10000)throw Error('maximum 10,000 lines');
 const bad=[],out=rows.map((line,i)=>{if(!line.trim())return '';const m=line.trim().match(/^(\d{1,4})([-/.])(\d{1,2})\2(\d{1,4})$/);if(!m){bad.push(i+1);return line}
 const p=[m[1],m[3],m[4]],y=p[order.indexOf('Y')],mo=p[order.indexOf('M')],d=p[order.indexOf('D')];
 if(y.length!==4||mo.length>2||d.length>2||+y<1900||+y>9999){bad.push(i+1);return line}
 const z=new Date(Date.UTC(+y,+mo-1,+d));if(z.getUTCFullYear()!==+y||z.getUTCMonth()!==+mo-1||z.getUTCDate()!==+d){bad.push(i+1);return line}
 const parts={Y:y,M:mo.padStart(2,'0'),D:d.padStart(2,'0')};return [...target].map(k=>parts[k]).join(target==='YMD'?'-':'/');
 });
 if(bad.length)throw Error((ko?'유효하지 않은 날짜 행: ':'Invalid date lines: ')+bad.slice(0,40).join(', ')+(bad.length>40?' …':''));
 return {text:out.join('\n')};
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

if(typeof document!=='undefined'){
 const btn=document.getElementById('qualityExample');if(btn)btn.addEventListener('click',()=>{const form=document.getElementById('toolForm');form.reset();document.getElementById('dates').value="29/02/2028\n\n03/04/2026";document.getElementById('order').value='DMY';document.getElementById('target').value='MDY';document.getElementById('dates').focus();});
}
