'use strict';
function format(bytes){
const b=bytes;if(b.length<12)return 'unknown';
if(b[0]===255&&b[1]===216&&b[2]===255)return 'jpeg';
if([137,80,78,71,13,10,26,10].every((v,i)=>b[i]===v))return 'png';
const tag=(i)=>String.fromCharCode(...b.slice(i,i+4));
if(tag(4)==='ftyp'){const brands=[];for(let i=8;i+3<Math.min(b.length,64);i+=4)brands.push(tag(i));if(brands.some(x=>['heic','heix','hevc','hevx','mif1','msf1'].includes(x)))return brands.some(x=>['avif','avis'].includes(x))?'unknown':'heif';}
return 'unknown';
}
function assess({type,size,width,height,decoded},locale){
if(locale==='ko')return {type:type==='jpeg',size:size>0&&size<=500000,dimensions:!!decoded&&width>=395&&width<=431&&height>=507&&height<=550,decoded:!!decoded};
return {type:['jpeg','png','heif'].includes(type),size:size>=54000&&size<=10000000,decoded:!!decoded};
}
if(typeof module!=='undefined')module.exports={format,assess};
if(typeof document!=='undefined'){
const ko=document.documentElement.lang==='ko',f=document.getElementById('toolForm'),out=document.getElementById('out'),s=document.getElementById('status');let seq=0;
function clear(){seq++;out.textContent='';s.textContent='';}
f.addEventListener('input',clear);
f.addEventListener('reset',clear);
f.addEventListener('submit',async e=>{e.preventDefault();clear();const run=seq;
try{const file=document.getElementById('photo').files[0];if(!file||file.size>12000000)throw Error(ko?'12 MB 이하 파일만 검사할 수 있습니다.':'Choose a file no larger than 12 MB.');
const type=format(new Uint8Array(await file.slice(0,64).arrayBuffer()));let width=0,height=0,decoded=false;
if(type!=='unknown'){let url=URL.createObjectURL(file);try{const im=new Image();im.src=url;await im.decode();width=im.naturalWidth;height=im.naturalHeight;decoded=width>0&&height>0;}catch{}finally{URL.revokeObjectURL(url);}}
if(seq!==run)return;const v=assess({type,size:file.size,width,height,decoded},ko?'ko':'en'),yes=x=>x?(ko?'조건 충족':'Meets check'):(ko?'조건 미충족 또는 확인 불가':'Fails or unverified');
out.textContent=[(ko?'감지된 형식: ':'Detected format: ')+type+' — '+yes(v.type),(ko?'파일 크기: ':'File size: ')+file.size+' bytes — '+yes(v.size),(ko?'디코딩: ':'Decode: ')+yes(v.decoded),(ko?'픽셀 크기: ':'Pixel dimensions: ')+(decoded?width+' × '+height:(ko?'확인 불가':'Unavailable'))+(ko?' — '+yes(v.dimensions):''),ko?'얼굴 크기·배경·촬영일·보정 여부는 확인하지 않습니다.':'Face framing, background, photo age and edits are not checked.'].join('\n');
s.textContent=ko?'파일 항목만 검사했습니다. 외교부 공식 검사와 심사를 이용하세요.':'File checks only. Use the official renewal photo tool and review.';document.dispatchEvent(new Event('toolbox:complete'));
}catch(e){if(seq===run)s.textContent=e.message;}});
}

