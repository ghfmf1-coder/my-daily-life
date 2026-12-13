'use strict';
function compute(v,lang='en'){
const ko=lang==='ko',lines=String(v.rows||'').replace(/\r\n?/g,'\n').split('\n').filter(x=>x.trim());
if(!lines.length||lines.length>100)throw Error('1–100 shifts');
const parse=s=>{if(!/^\d{2}:\d{2}$/.test(s))throw Error('time');const [h,m]=s.split(':').map(Number);if(h>23||m>59)throw Error('time');return h*60+m};
const date=s=>{if(!/^\d{4}-\d{2}-\d{2}$/.test(s)||s<'1900-01-01')throw Error('date');let d=new Date(s+'T00:00:00Z');if(!Number.isFinite(+d)||d.toISOString().slice(0,10)!==s)throw Error('date');return +d/60000};
const first=date(v.week),last=first+7*1440,shifts=[];
for(let i=0;i<lines.length;i++){try{
const p=lines[i].trim().split(/\s+/);if(p.length!==5)throw Error();
const [day,start,end,overnight,breaks]=p;const d=date(day),a=parse(start),b=parse(end)+(overnight==='next'?1440:0);
if(!['same','next'].includes(overnight)||!/^\d{1,4}$/.test(breaks)||b<=a||b-a>1440||+breaks>b-a||d<first||d+b>last)throw Error();
shifts.push({a:d+a,b:d+b,net:b-a-Number(breaks),day});
}catch{throw Error((ko?'근무기록 오류 행: ':'Invalid shift line: ')+(i+1));}}
shifts.sort((a,b)=>a.a-b.a);for(let i=1;i<shifts.length;i++)if(shifts[i].a<shifts[i-1].b)throw Error(ko?'근무 시간이 겹칩니다.':'Overlapping shifts');
const totals={};let total=0;for(const x of shifts){total+=x.net;totals[x.day]=(totals[x.day]||0)+x.net;}
const h=n=>Math.floor(n/60)+(ko?'시간 ':'h ')+(n%60)+(ko?'분':'m');
return {total,over:Math.max(0,total-2400),text:[ko?'근무 시작일 기준 합계':'Totals by shift start date',...Object.entries(totals).map(([d,n])=>d+': '+h(n)),(ko?'주간 실제 입력 근로시간: ':'Weekly logged work time: ')+h(total),(ko?'40시간 초과분 (참고): ':'Time above 40 hours (reference): ')+h(Math.max(0,total-2400))].join('\n')};
}

if(typeof module!=='undefined')module.exports={compute};
if(typeof document!=='undefined'){
const ko=document.documentElement.lang==='ko',form=document.getElementById('toolForm'),out=document.getElementById('out'),status=document.getElementById('status');
form.addEventListener('submit',e=>{e.preventDefault();out.textContent='';status.textContent='';try{out.textContent=compute(Object.fromEntries(new FormData(form)),ko?'ko':'en').text;status.textContent=ko?'처리 완료. 입력 기준과 대조하세요.':'Calculated. Verify against your source records.';document.dispatchEvent(new Event('toolbox:complete'));}catch(e){status.textContent=ko?(/[가-힣]/.test(e.message)?e.message:'근무일과 시각을 확인하세요. 한 번에 1~100건을 입력할 수 있습니다.'):'Unable to process: '+e.message}});
form.addEventListener('input',()=>{out.textContent='';status.textContent=''});
form.addEventListener('reset',()=>{out.textContent='';status.textContent=''});
}

if(typeof document!=='undefined'){
 const btn=document.getElementById('qualityExample');if(btn)btn.addEventListener('click',()=>{const form=document.getElementById('toolForm');form.reset();document.getElementById('rows').value="2026-12-07 08:00 17:00 same 60\n2026-12-08 22:00 06:00 next 30";document.getElementById('week').value='2026-12-07';document.getElementById('rows').focus();});
}
