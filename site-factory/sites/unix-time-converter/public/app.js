'use strict';

const lang = document.documentElement.lang === 'en' ? 'en' : 'ko';
const messages = {
  ko: {
    invalid: '지원 범위 안의 정수 타임스탬프를 입력하세요.',
    local: '기기 현지 시각',
    ready: '변환 완료',
    copied: '결과를 복사했어요.',
    copyFailed: '자동 복사를 사용할 수 없습니다. 선택된 결과를 직접 복사하세요.',
  },
  en: {
    invalid: 'Enter an integer timestamp within the supported range.',
    local: 'Device local time',
    ready: 'Converted',
    copied: 'Result copied.',
    copyFailed: 'Automatic copy is unavailable. Copy the selected text manually.',
  },
}[lang];

const form = document.querySelector('#converter');
const input = document.querySelector('#stamp');
const unit = document.querySelector('#unit');
const output = document.querySelector('#out');
const status = document.querySelector('#status');
const copy = document.querySelector('#copy');

function clearResult() {
  output.value = '';
  copy.disabled = true;
  status.textContent = '';
}

function convert() {
  clearResult();
  const raw = input.value.trim();
  const milliseconds = Number(raw) * (unit.value === 's' ? 1000 : 1);
  const date = new Date(milliseconds);

  if (!/^[+-]?\d+$/.test(raw) || !Number.isSafeInteger(milliseconds) || Number.isNaN(date.getTime())) {
    status.textContent = messages.invalid;
    return;
  }

  const zone = Intl.DateTimeFormat().resolvedOptions().timeZone;
  output.value = `UTC: ${date.toISOString()}\n${messages.local} (${zone}): ${date.toLocaleString(lang === 'ko' ? 'ko-KR' : 'en-US')}`;
  copy.disabled = false;
  status.textContent = messages.ready;
}

form.addEventListener('submit', event => {
  event.preventDefault();
  convert();
});
form.addEventListener('input', clearResult);
form.addEventListener('change', clearResult);
form.addEventListener('reset', clearResult);
document.querySelector('#now').addEventListener('click', () => {
  input.value = String(Math.floor(Date.now() / 1000));
  unit.value = 's';
  convert();
});
copy.addEventListener('click', async () => {
  try {
    await navigator.clipboard.writeText(output.value);
    status.textContent = messages.copied;
  } catch {
    output.select();
    status.textContent = messages.copyFailed;
  }
});
