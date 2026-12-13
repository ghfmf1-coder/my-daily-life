'use strict';
function splitCsv(input,size,withHeader=true,bom=false){
 if(typeof input!=='string'||!Number.isInteger(size)||size<1||size>100000)throw Error('input');
 if(input.charCodeAt(0)===0xfeff)input=input.slice(1);
 if(!input.length)throw Error('empty');
 const records=[];let start=0,quoted=false,fieldStart=true,afterQuote=false,cols=1,width=null;
 function finish(end){const row=input.slice(start,end);if(width===null)width=cols;else if(cols!==width)throw Error('inconsistent columns');records.push(row);if(records.length>200001)throw Error('record limit');cols=1;fieldStart=true;afterQuote=false;}
 for(let i=0;i<input.length;i++){
  const c=input[i];
  if(quoted){if(c==='"'){if(input[i+1]==='"')i++;else{quoted=false;afterQuote=true;}}continue;}
  if(c==='"'){if(!fieldStart||afterQuote)throw Error('invalid quote');quoted=true;fieldStart=false;continue;}
  if(c===','){cols++;fieldStart=true;afterQuote=false;continue;}
  if(c==='\r'||c==='\n'){finish(i);if(c==='\r'&&input[i+1]==='\n')i++;start=i+1;continue;}
  if(afterQuote)throw Error('characters after quote');fieldStart=false;
 }
 if(quoted)throw Error('unclosed quote');
 if(start<input.length)finish(input.length);
 const header=withHeader?records.shift():null;
 if(!records.length)throw Error('no data rows');
 const parts=Math.ceil(records.length/size);if(parts>200)throw Error('too many parts');
 const files=[];
 for(let i=0;i<records.length;i+=size){const rows=records.slice(i,i+size);files.push({count:rows.length,text:(bom?'\ufeff':'')+(header===null?rows:[header,...rows]).join('\r\n')+'\r\n'});}
 return {rows:records.length,files};
}
if(typeof module!=='undefined')module.exports={splitCsv};
if(typeof document!=='undefined'){
 const ko=document.documentElement.lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status'),downloads=document.getElementById('downloads');
 let urls=[];let seq=0;
 function clear(){urls.forEach(u=>URL.revokeObjectURL(u));urls=[];downloads.replaceChildren();out.textContent='';status.textContent='';}
 form.addEventListener('submit',async e=>{e.preventDefault();const run=++seq;clear();try{
  const file=document.getElementById('file').files[0];if(!file||file.size>20*1024*1024)throw Error('file size');
  const decoder=new TextDecoder('utf-8',{fatal:true});const input=decoder.decode(await file.arrayBuffer());
  if(run!==seq)return;
  const data=splitCsv(input,Number(document.getElementById('size').value),document.getElementById('header').checked,document.getElementById('bom').checked);
  out.textContent=ko?'데이터 행 '+data.rows+'개 / 파일 '+data.files.length+'개':'Data rows: '+data.rows+' / Files: '+data.files.length;
  const base=file.name.replace(/\.csv$/i,'').replace(/[^a-zA-Z0-9가-힣_-]/g,'_').slice(0,80)||'split';
  data.files.forEach((part,i)=>{const url=URL.createObjectURL(new Blob([part.text],{type:'text/csv;charset=utf-8'}));urls.push(url);const a=document.createElement('a');a.href=url;a.download=base+'-part-'+String(i+1).padStart(3,'0')+'.csv';a.textContent=a.download+' ('+part.count+(ko?'행)':' rows)');a.style.display='block';a.style.padding='10px';downloads.append(a);});
  status.textContent=ko?'각 파일을 선택해 다운로드하세요.':'Download each part using the links.';
;document.dispatchEvent(new Event('toolbox:complete')); }catch(err){if(run===seq){clear();status.textContent=(ko?'실패: UTF-8 CSV, 동일 열 수, 올바른 따옴표, 최대 20 MB 및 200개 분할 제한을 확인하세요.':'Failed: check UTF-8 encoding, consistent columns, valid quotes, 20 MB file size and 200-part limit.');}}});
 form.addEventListener('input',()=>{seq++;clear()});
 form.addEventListener('reset',()=>{seq++;clear()});window.addEventListener('pagehide',clear);
}
