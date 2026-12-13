(() => {
  'use strict';
  const en=document.documentElement.lang==='en';
  const form=document.querySelector('form#calc,form#toolForm');
  const result=document.querySelector('#result,#out,#output');
  const status=document.querySelector('#status');
  if(form){
    const error=document.createElement('div');
    error.className='ab-error';
    error.setAttribute('role','alert');
    form.parentNode.insertBefore(error,form.nextSibling);
    // Keep native min/max/step validation and focus. Show the first failure
    // in the language of the page even when the device language differs.
    form.addEventListener('invalid', e=>{
      const field=e.target;
      if(form.querySelector(':invalid')!==field)return;
      const v=field.validity;
      const label=field.labels?.[0]?.innerText?.split('\n')[0]?.trim() || field.getAttribute('aria-label');
      const message=v.rangeUnderflow ? (en?'Minimum value: ':'최솟값은 ')+field.min+(en?'':'입니다.')
        : v.rangeOverflow ? (en?'Maximum value: ':'최댓값은 ')+field.max+(en?'':'입니다.')
        : v.valueMissing ? (en?'Complete this field.':'필수 항목을 입력하거나 선택하세요.')
        : v.stepMismatch ? (en?'Check the allowed increment: ':'입력 단위를 확인하세요. ')+field.step
        : (en?'Check the format.':'입력 형식을 확인하세요.');
      error.textContent=(label?label+' · ':'')+message;
    },true);
    for(const type of ['input','reset','submit']){
      form.addEventListener(type,()=>{error.textContent=''},true);
    }
    if(result) result.setAttribute('aria-live','polite');
  }
  document.addEventListener('toolbox:complete',()=>{
    if(!matchMedia('(max-width:600px)').matches)return;
    const target=status?.textContent ? status : result;
    if(!target || !target.getClientRects().length)return;
    const box=target.getBoundingClientRect();
    if(box.top<0 || box.top>innerHeight-140)
      target.scrollIntoView({block:'center',behavior:'instant'});
  });
})();
