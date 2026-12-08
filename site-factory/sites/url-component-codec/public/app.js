'use strict';
function transform(text,action,mode='component'){
 if(typeof text!=='string'||!text.length||text.length>200000)throw Error('input');
 if(!['encode','decode'].includes(action)||!['component','form'].includes(mode))throw Error('mode');
 if(mode==='component')return action==='encode'?encodeURIComponent(text):decodeURIComponent(text);
 if(action==='decode')return decodeURIComponent(text.replace(/\+/g,' '));
 // Validate UTF-16 before URLSearchParams would replace an unpaired surrogate.
 encodeURIComponent(text);
 return new URLSearchParams([['v',text]]).toString().slice(2);
}
if(typeof module!=='undefined')module.exports={transform};
if(typeof document!=='undefined'){
 const ko=window.ABREDA_LANG==='ko',src=document.querySelector('#src'),result=document.querySelector('#result'),status=document.querySelector('#status'),copy=document.querySelector('#copy'),mode=document.querySelector('#mode');
 const useResult=document.getElementById('useResult');let valid=false;
 function clear(){valid=false;result.textContent='';status.textContent='';copy.disabled=true;useResult.disabled=true}
 src.addEventListener('input',clear);mode.addEventListener('change',clear);
 for(const [id,action] of [['encodeAction','encode'],['decodeAction','decode']])document.getElementById(id).addEventListener('click',()=>{clear();try{
 result.textContent=transform(src.value,action,mode.value);valid=true;copy.disabled=false;useResult.disabled=false;
 status.textContent=ko?'변환 완료. 결과를 확인하세요.':'Converted. Check the result.';
 }catch(e){status.textContent=ko?'변환 실패: 빈 입력, 길이 또는 잘못된 퍼센트·문자 인코딩을 확인하세요.':'Conversion failed: check empty input, length, percent escapes or invalid character encoding.'}});
 document.querySelector('#qualityExample').addEventListener('click',()=>{src.value='한글 a+b&c';mode.value='component';clear();src.focus()});
 document.querySelector('#useResult').addEventListener('click',()=>{if(!valid)return;src.value=result.textContent;clear();src.focus()});
 copy.addEventListener('click',async()=>{if(!valid)return;try{await navigator.clipboard.writeText(result.textContent);status.textContent=ko?'복사 완료':'Copied'}catch{status.textContent=ko?'결과를 선택해 직접 복사하세요.':'Select the result and copy it manually.'}});
 clear();
}
