'use strict';
function parseCsv(text){
if(text.charCodeAt(0)===0xfeff)text=text.slice(1);if(!text||text.length>2000000)throw Error('empty or oversized input');
const rows=[];let row=[],field='',quoted=false,closed=false,started=false;
const push=()=>{if(field.length>32767)throw Error('cell exceeds 32767 characters');if(/[\x00-\x08\x0b\x0c\x0e-\x1f\uFFFE\uFFFF\uD800-\uDFFF]/u.test(field))throw Error('unsupported XML character');row.push(field);if(row.length>200)throw Error('maximum 200 columns');field='';closed=false;started=false};
const finish=()=>{push();rows.push(row);if(rows.length>10000)throw Error('maximum 10000 rows');row=[]};
for(let i=0;i<text.length;i++){const c=text[i];if(quoted){if(c==='"'){if(text[i+1]==='"'){field+='"';i++}else{quoted=false;closed=true}}else field+=c;continue}
if(c==='"'){if(started||closed)throw Error('invalid quote');started=true;quoted=true;continue}
if(c===','){push();continue}
if(c==='\n'||c==='\r'){finish();if(c==='\r'&&text[i+1]==='\n')i++;continue}
if(closed)throw Error('invalid data after quote');started=true;field+=c;}
if(quoted)throw Error('unclosed quote');if(row.length||started||closed||field)finish();if(!rows.length)throw Error('empty input');return rows;
}
const xml=s=>String(s).replace(/_(?=x[0-9a-f]{4}_)/gi,'_x005F_').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/\r/g,'&#13;');
const enc=new TextEncoder();
function crc32(bytes){let c=0xffffffff;for(const b of bytes){c^=b;for(let k=0;k<8;k++)c=(c>>>1)^((c&1)?0xedb88320:0)}return (c^0xffffffff)>>>0;}
function zip(entries){const local=[],central=[];let offset=0;const buf=n=>{const a=new Uint8Array(n);return [a,new DataView(a.buffer)]};
for(const [name,body] of entries){const key=enc.encode(name),data=enc.encode(body),crc=crc32(data),[h,d]=buf(30);d.setUint32(0,0x04034b50,true);d.setUint16(4,20,true);d.setUint16(12,33,true);d.setUint32(14,crc,true);d.setUint32(18,data.length,true);d.setUint32(22,data.length,true);d.setUint16(26,key.length,true);local.push(h,key,data);
const [c,v]=buf(46);v.setUint32(0,0x02014b50,true);v.setUint16(4,20,true);v.setUint16(6,20,true);v.setUint16(14,33,true);v.setUint32(16,crc,true);v.setUint32(20,data.length,true);v.setUint32(24,data.length,true);v.setUint16(28,key.length,true);v.setUint32(42,offset,true);central.push(c,key);offset+=h.length+key.length+data.length;}
const size=central.reduce((s,x)=>s+x.length,0),[tail,d]=buf(22);d.setUint32(0,0x06054b50,true);d.setUint16(8,entries.length,true);d.setUint16(10,entries.length,true);d.setUint32(12,size,true);d.setUint32(16,offset,true);const output=new Uint8Array(offset+size+22);let at=0;for(const p of [...local,...central,tail]){output.set(p,at);at+=p.length}return output;}
function col(i){let s='';for(let n=i+1;n;n=Math.floor((n-1)/26))s=String.fromCharCode(65+(n-1)%26)+s;return s}
function build(text){const rows=parseCsv(text),count=rows.reduce((s,r)=>s+r.length,0);if(count>250000)throw Error('maximum 250000 cells');
const sheet='<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>'+rows.map((r,i)=>'<row r="'+(i+1)+'">'+r.map((v,j)=>'<c r="'+col(j)+(i+1)+'" t="inlineStr"><is><t xml:space="preserve">'+xml(v)+'</t></is></c>').join('')+'</row>').join('')+'</sheetData></worksheet>';
const entries=[
['[Content_Types].xml','<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/></Types>'],
['_rels/.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>'],
['xl/workbook.xml','<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Data" sheetId="1" r:id="rId1"/></sheets></workbook>'],
['xl/_rels/workbook.xml.rels','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/></Relationships>'],
['xl/worksheets/sheet1.xml',sheet]];
return {bytes:zip(entries),rows:rows.length,cells:count};}
if(typeof module!=='undefined')module.exports={parseCsv,build};
if(typeof document!=='undefined'){
const ko=document.documentElement.lang==='ko',f=document.getElementById('toolForm'),out=document.getElementById('out'),s=document.getElementById('status'),dl=document.getElementById('download');let result=null,seq=0;
function clear(){seq++;result=null;dl.disabled=true;out.textContent='';s.textContent='';}
f.addEventListener('input',clear);
f.addEventListener('reset',clear);
f.addEventListener('submit',async e=>{e.preventDefault();clear();const run=seq;try{const file=document.getElementById('file').files[0],pasted=document.getElementById('csv').value;if(file&&pasted.trim())throw Error(ko?'파일과 붙여넣기 중 하나만 사용하세요.':'Choose a file or paste text, not both.');if(file&&file.size>4000000)throw Error('maximum file 4 MB');
const data=file?new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer()):pasted;if(run!==seq)return;result=build(data);out.textContent=(ko?'행: ':'Rows: ')+result.rows+' / '+(ko?'셀: ':'Cells: ')+result.cells;dl.disabled=false;s.textContent=ko?'XLSX 생성 완료. 모든 셀은 텍스트입니다.':'XLSX created. All cells are stored as text.';document.dispatchEvent(new Event('toolbox:complete'));
}catch(e){if(run===seq)s.textContent=ko?(/[가-힣]/.test(e.message)?e.message:'UTF-8 CSV 파일(4 MB 이하)의 따옴표, 행·열 수와 셀 길이를 확인하세요.'):e.message}});
dl.addEventListener('click',()=>{if(!result)return;const url=URL.createObjectURL(new Blob([result.bytes],{type:'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'}));const a=document.createElement('a');a.href=url;a.download='converted-data.xlsx';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});
}


if(typeof document!=='undefined'){
 const btn=document.getElementById('qualityExample');if(btn)btn.addEventListener('click',()=>{const form=document.getElementById('toolForm');form.reset();document.getElementById('csv').value="id,name,note\r\n001,한글,\"first line\nsecond line\"\r\n000123,상품,\"=1+1\"\r\n";document.getElementById('file').value='';document.getElementById('csv').focus();});
}
