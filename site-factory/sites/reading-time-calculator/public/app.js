'use strict';
function compute(pages,rate){
 if(!Number.isSafeInteger(pages)||pages<0||pages>1000000||!Number.isFinite(rate)||rate<=0||rate>1000000)throw Error('invalid input');
 const hours=pages/rate,minutes=hours*60;
 if(!Number.isFinite(minutes)||minutes>Number.MAX_SAFE_INTEGER)throw Error('range');
 const rounded=Math.round(minutes);
 return {hours,minutes,wholeHours:Math.floor(rounded/60),remainingMinutes:rounded%60,subMinute:minutes>0&&rounded===0};
}
if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
 const ko=document.documentElement.lang==='ko',f=document.getElementById('calc'),out=document.getElementById('result');
 f.addEventListener('submit',e=>{e.preventDefault();out.textContent='';try{const r=compute(f.elements.a.valueAsNumber,f.elements.b.valueAsNumber);
 out.textContent=(ko?'남은 독서 시간: ':'Reading time: ')+(r.subMinute?(ko?'1분 미만':'Under 1 minute'):r.wholeHours+(ko?'시간 ':' h ')+r.remainingMinutes+(ko?'분':' min'));
 document.dispatchEvent(new Event('toolbox:complete'));
 }catch{out.textContent=ko?'페이지 수와 독서 속도의 입력 범위를 확인하세요.':'Check the page count and reading rate.'}});
 f.addEventListener('input',()=>{out.textContent=''});
 f.addEventListener('reset',()=>{out.textContent=''});
 document.getElementById('qualityExample').addEventListener('click',()=>{f.reset();f.elements.a.value=100;f.elements.b.value=40});
}
