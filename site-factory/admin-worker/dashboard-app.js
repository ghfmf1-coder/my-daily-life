(()=>{'use strict';
const $=id=>document.getElementById(id);const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const seed=(window.TOOLBOX_SNAPSHOT||[]).map((x,i)=>({serviceId:x.url,url:x.url,title:x.title,kind:new URL(x.url).hostname==='abreda.com'&&new URL(x.url).pathname.startsWith('/tools/')?'tool_page':'independent_site',origin:'first_party_directory',status:'catalog_snapshot',lastSeenAt:'2026-10-21',cfProject:null,cfDeploymentId:null}));
let services=seed,report=null,source='snapshot',statusRows=[],sources={},view='overview',registryRevision=null,statusFailed=false,reportFailed=false;
const pageTitles={keywords:['키워드 시장조사','국가별 Google Ads 검색량과 광고 지표를 조회합니다.'],overview:['운영 현황','배포, 방문, 검색 성과를 한곳에서 확인하세요.'],services:['서비스 관리','공식 목록과 성공한 배포가 자동으로 반영되는 원장'],performance:['성과 기록','확인된 원천 데이터와 집계 지연을 구분해 표시'],sources:['데이터 연결 상태','각 데이터 출처와 마지막 갱신 상태']};
const defined=(v)=>v!==null&&v!==undefined&&v!==''&&Number.isFinite(Number(v));
const number=v=>defined(v)?Number(v).toLocaleString('ko-KR'):'—';
const won=v=>defined(v)?'₩'+Number(v).toLocaleString('ko-KR'):'—';
const meta=s=>{if(!s)return '—';try{return new URL(s).hostname}catch{return '—'}};
function showMessage(text,type='warn'){$('alert').hidden=!text;$('alert').textContent=text||'';$('alert').style.borderColor=type==='error'?'#f1bfc2':'#ead7b8'}
function navigate(name){view=name;for(const el of document.querySelectorAll('.page'))el.hidden=el.id!=='page-'+name;for(const el of document.querySelectorAll('[data-page]'))el.classList.toggle('selected',el.dataset.page===name);$('page-title').textContent=pageTitles[name][0];$('page-subtitle').textContent=pageTitles[name][1];$('sidebar').classList.remove('open');window.location.hash=name; if(name==='performance'&&!report)loadReport();}
function sourceChip(state){const s=String(state||'').toLowerCase().trim();if(['ok','connected','success'].includes(s))return{label:'정상',css:'ok'};if(['error','failed'].includes(s))return{label:'오류',css:'error'};if(['partial','no_rows'].includes(s))return{label:s==='no_rows'?'보고 자료 없음':'부분 연결',css:'warn'};if(s==='stale')return{label:'갱신 지연',css:'warn'};if(s==='pending')return{label:'집계 대기',css:'warn'};if(['unconnected','source_unconnected','disconnected','unconfigured'].includes(s))return{label:'미연결',css:''};return{label:'확인 필요',css:'warn'}}
function sourceInfo(){const map=new Map(statusRows.map(r=>[r.source,String(r.status||'')]));if(statusFailed)return ['CATALOG','GSC','VISIT','ADSENSE','BUFFER'].map((key,i)=>({key,title:['도구 목록','Google 검색 실적','방문 세션','광고 수익','SNS 관제센터'][i],description:'연결 상태 API 조회 실패',status:'error',detail:'새로고침 후 확인하세요. 연결 없음으로 단정하지 않습니다.',time:null}));return [
 {key:'CATALOG',title:'도구 목록',description:source==='live'?'공식 사이트 목록 / Cloudflare 배포':'공식 사이트 목록 · 2026-10-21 스냅샷',status:source==='live'?(map.get('CATALOG')||'partial'):'unconnected',detail:statusRows.find(r=>r.source==='CATALOG')?.detail||'동기화 서버 연결 전',time:statusRows.find(r=>r.source==='CATALOG')?.last_check_at},
 {key:'GSC',title:'Google 검색 실적',description:'Google Search Console · 최종 확정된 날짜/페이지별 실적',status:map.get('GSC')||'unconnected',detail:statusRows.find(r=>r.source==='GSC')?.detail||'OAuth 조회 권한 또는 확정 자료 연결 필요',time:statusRows.find(r=>r.source==='GSC')?.last_check_at},
 {key:'VISIT',title:'방문 세션',description:'Supabase 브라우저 비콘 · 고유 방문자와 구분',status:map.get('VISIT')||'pending',detail:statusRows.find(r=>r.source==='VISIT')?.detail||'연결 확인 중',time:statusRows.find(r=>r.source==='VISIT')?.last_check_at},
 {key:'ADSENSE',title:'광고 수익',description:'Google AdSense 실제 승인 계정의 보고값',status:map.get('ADSENSE')||'unconnected',detail:statusRows.find(r=>r.source==='ADSENSE')?.detail||'AdSense 연결 및 승인 상태 미확인',time:statusRows.find(r=>r.source==='ADSENSE')?.last_check_at},
 {key:'BUFFER',title:'SNS 관제센터',description:'Buffer / Make · SNS 연결 상태',status:map.get('BUFFER')||'pending',detail:statusRows.find(r=>r.source==='BUFFER')?.detail||'연결 확인 중',time:statusRows.find(r=>r.source==='BUFFER')?.last_check_at}];}
function sourceRows(){const list=sourceInfo();$('source-summary').innerHTML=list.slice(0,4).map(s=>{const c=sourceChip(s.status);return `<div class="source-item"><div class="source-name">${esc(s.title)}<small>${esc(s.description)}</small></div><span class="chip ${c.css}">${c.label}</span></div>`}).join('');$('source-rows').innerHTML=list.map(s=>{const c=sourceChip(s.status);return `<article class="source-card"><div class="panel-head"><h3>${esc(s.title)}</h3><span class="chip ${c.css}">${c.label}</span></div><p>${esc(s.description)}</p><p>${esc(s.detail)}</p><div class="time">마지막 수집: ${esc(s.time||'확인되지 않음')}</div></article>`}).join('')}
function overview(){const inside=services.filter(x=>x.kind==='tool_page').length;const outside=services.filter(x=>x.kind==='independent_site').length;$('kpi-services').textContent=number(services.length);$('kpi-services-hint').textContent=source==='live'?(statusRows.some(r=>r.source==='CATALOG'&&r.status==='ok')?'공식 목록·Cloudflare 배포 대조 완료':'공식 목록 연결 · Cloudflare 대조 확인 필요'):'2026-10-21 공식 목록 스냅샷';$('kpi-sites').textContent=number(outside);$('ring-total').textContent=number(services.length);$('cover-ring').style.background=`conic-gradient(#496fd7 0 ${outside/Math.max(1,services.length)*100}%,#87afec ${outside/Math.max(1,services.length)*100}% 100%)`;$('cover-legend').innerHTML=`<div class="legend-line"><span><span class="swatch"></span>별도 주소 기반</span><b>${outside}</b></div><div class="legend-line"><span><span class="swatch alt"></span>홈페이지 내부 도구</span><b>${inside}</b></div>`;$('recent-services').innerHTML=services.slice(0,8).map(s=>`<a class="service-small" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer"><span class="service-icon">${s.kind==='tool_page'?'◈':'↗'}</span><div style="min-width:0"><div class="service-title">${esc(s.title)}</div><div class="service-url">${esc(meta(s.url))}</div></div></a>`).join('');let visitor=report?.entries?.filter(x=>defined(x.visitors?.value))||[];let earn=report?.entries?.filter(x=>defined(x.earnings?.value))||[]; $('kpi-visitors').textContent=visitor.length>0?number(visitor.reduce((a,x)=>a+Number(x.visitors.value),0)):'—'; $('kpi-visitors-hint').textContent=visitor.length>0?`기록된 ${visitor.length}/${report?.entries?.length||services.length}개 서비스 합계 · 고유 이용자 아님 · 사람 추정 세션`:(report?.legacy?.available?'선택일 수집 기록 없음 · 0으로 간주하지 않음':reportFailed?'성과 API 조회 오류':'방문 원천 조회 필요');$('kpi-revenue').textContent=earn.length>0?won(earn.reduce((a,x)=>a+Number(x.earnings.value),0)):'—';$('kpi-revenue-hint').textContent=earn.length>0?`AdSense 기록 ${earn.length}개 서비스 합계`:(sourceInfo().find(x=>x.key==='ADSENSE')?.status==='no_rows'?'연결 정상 · 보고 자료 없음':sourceInfo().find(x=>x.key==='ADSENSE')?.status==='error'?'광고 조회 오류':'광고 보고 자료 미확인');sourceRows();}
function rowServices(){const q=$('filter-input').value.trim().toLocaleLowerCase('ko-KR'),kind=$('filter-kind').value;const filtered=services.filter(s=>(kind==='all'||s.kind===kind)&&(!q||(s.title+' '+s.url).toLocaleLowerCase('ko-KR').includes(q)));$('services-tbody').innerHTML=filtered.length?filtered.map(s=>`<tr><td><div class="table-name">${esc(s.title)}</div><div class="table-url" title="${esc(s.url)}">${esc(s.url)}</div></td><td><span class="type">${s.kind==='tool_page'?'내부 도구':'별도 주소'}</span></td><td><span class="chip ${['listed','deployed_success'].includes(s.status)?'ok':''}">${esc(s.status==='catalog_snapshot'?'목록 스냅샷':s.status==='listed'?'공식 목록':s.status==='deployed_not_listed'?'배포 성공·목록 미등록':s.status==='deployed_success'?'운영 배포 검증 완료':s.status)}</span></td><td>${esc(s.cfProject|| (s.origin==='first_party_directory'?'공식 목록':s.origin||'—'))}</td><td class="mono">${esc(s.lastSeenAt||'—')}</td><td><a class="linkout" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">열기 ↗</a></td></tr>`).join(''):'<tr><td colspan="6" class="muted">검색 결과가 없습니다.</td></tr>';$('services-footer').textContent=`${filtered.length}개 표시 / 전체 ${services.length}개 · ${source==='live'?'데이터 서버 연결':'2026-10-21 목록 스냅샷 (실시간 아님)'}`}
function visitCell(v,w){const labels={likely_human:'기존 브라우저 추정·미확인',bot:'알려진 봇',automated:'자동화·기존 봇 포함',unknown:'미확인'};const parts=Object.entries(v?.classification||{}).map(([key,c])=>`${esc(labels[key]||key)}: <b>${number(c.sessions)}</b>세션 / ${number(c.pageviews)}PV`);if(v?.legacyTotal)parts.push(`기존 전체(합산 제외): ${number(v.legacyTotal.sessions)}세션 / ${number(v.legacyTotal.pageviews)}PV`);const languageDetail=w?'🇰🇷 한국어 / 🇺🇸 영어 / 언어 미확인 (순방문자 아님, 페이지 언어):<br>'+[['d1','기준일'],['d7','7일'],['d30','30일']].map(([key,label])=>{const l=w[key]?.language;return label+': 한국어 '+number(l?.ko?.sessions)+' 방문 신호 / '+number(l?.ko?.pageviews)+' PV · 영어 '+number(l?.en?.sessions)+' 방문 신호 / '+number(l?.en?.pageviews)+' PV · 언어 미확인 '+number(l?.unknown?.sessions)+' 방문 신호 / '+number(l?.unknown?.pageviews)+' PV'}).join('<br>')+'<br>':'';const history=w?'<div style="min-width:200px;line-height:1.8">'+languageDetail+[['d1','기준일'],['d7','최근 7일'],['d30','최근 30일']].map(([key,label])=>{const x=w[key];return label+': <b>'+number(x?.sessions)+'</b> 기존 추정·미확인 / '+number(x?.pageviews)+' PV · 미확인: '+number(x?.unknownSessions)+' 방문 / '+number(x?.unknownPageviews)+' PV'}).join('<br>')+'<br>봇·자동화 제외(30일): '+number(w.d30?.excludedSessions)+' 세션 / '+number(w.d30?.excludedPageviews)+' PV<br>도구 완료: 수집 전<br>GA4: 별도 원천 · 자동 대조 미연결 · 합산 제외<br><small>'+esc(w.status==='error'?'원천 조회 오류':w.status==='no_report_row'?'원천 조회 정상 · 수집 전':'분류 원천 기록 있음')+' · 기록된 일자 합계 · 탭별 일일 세션 · 순방문자 아님</small></div>':'';return history+(parts.length?'<details><summary>기준일 분류·과거 기록</summary>'+parts.join('<br>')+'</details>':history?'':stateLabel(v,null))}
function stateLabel(cell,v){if(defined(v))return `<strong class="mono">${number(v)}</strong>`;let state=cell?.status||'source_unconnected';let map={source_unconnected:'미연결',no_final_row:'확정 자료 없음',pending:'집계 대기',no_report_row:'보고 자료 없음',error:'연동 오류',unverified:'연결 검증 기록 없음',stale:'갱신 지연',property_unavailable:'속성 접근 미확인',legacy_unclassified:'기존 미분류 기록'};return `<span class="muted">${esc(map[state]||'미확인')}</span>`}
function rowPerformance(){let rows=report?.entries?.length?report.entries:services.map(s=>({...s,visitors:{value:null,status:'source_unconnected'},search:{impressions:null,clicks:null,status:'source_unconnected'},earnings:{value:null,status:'source_unconnected'}}));$('performance-tbody').innerHTML=rows.map(r=>`<tr><td><div class="table-name">${esc(r.title)}</div><div class="table-url">${esc(r.url)}</div></td><td>${visitCell(r.visitors,r.visitWindows)}</td><td>${stateLabel(r.search,r.search?.impressions)}</td><td>${stateLabel(r.search,r.search?.clicks)}</td><td>${defined(r.earnings?.value)?won(r.earnings.value):stateLabel(r.earnings,null)}</td><td><span class="muted">방문: ${esc(r.visitWindows?.d30?.lastCollectedAt||r.visitors?.observedAt||'수집 전')}<br>검색: ${esc(r.search?.fetchedAt||'미확인')}<br>광고: ${esc(r.earnings?.fetchedAt||'미확인')}</span></td></tr>`).join('');$('performance-footer').textContent=`${$('report-date').value} · ${report?`방문은 한국 날짜 · 검색은 확정 보고서 날짜, ${report.searchFinalThrough||'미확인'}까지 조회 · 기존 성과 별도 보존`:'원천 연결 전: 공식 서비스 목록 표시 · 수치는 제공되지 않음'}`;overview()}
async function api(path,options={}){const r=await fetch(path,{credentials:'same-origin',cache:'no-store',...options});let body=await r.json().catch(()=>null);if(!r.ok)throw new Error(body?.error||`HTTP ${r.status}`);return body}
async function loadServices(){try{const data=await api('/api/reporting/services');if(!Array.isArray(data.entries)||!data.entries.length)throw Error('동기화된 목록 없음');services=data.entries;source='live';$('source-tag').textContent='서버 연결';$('source-tag').className='state-tag ok';showMessage('');}catch(e){source='snapshot';services=seed;$('source-tag').textContent='기준 목록 · 미연결';$('source-tag').className='state-tag warn';showMessage('서비스 API 조회에 실패해 2026-10-21 기준 목록을 표시합니다. 현재 배포 여부나 최신 데이터로 간주하지 마세요.')}rowServices();overview();}
async function loadStatus(){try{const s=await api('/api/reporting/status');statusRows=s.sync||[];statusFailed=false;}catch{statusFailed=true;}sourceRows()}
async function loadReport(){const day=$('report-date').value;try{const r=await api('/api/reporting/performance?date='+encodeURIComponent(day));if(!Array.isArray(r.entries))throw Error('성과 구조 확인 불가');report=r;reportFailed=false;}catch{report=null;reportFailed=true;}rowPerformance();renderHistory()}
function renderHistory(){
 const history=report?.history||[],daily=report?.legacyDaily||[];
 const table=(rows)=>'<div class="table-scroller"><table><thead><tr><th>서비스 / 날짜</th><th>세션</th><th>페이지뷰</th><th>원천 / 갱신</th></tr></thead><tbody>'+rows.map(m=>`<tr><td>${esc(m.title)}<br>${esc(m.date||m.visit_day)}</td><td>${number(m.visitors??m.visits)}</td><td>${number(m.pageviews)}</td><td>${esc(m.source||'기존 일별 전체 합계 · 분류 혼합')}<br>${esc(m.updatedAt||m.updated_at)}</td></tr>`).join('')+'</tbody></table></div>';
 $('legacy-history').innerHTML='<h3>기존 일별 원본 · 분류별 세션/요약에 합산하지 않음</h3>'+(daily.length?table(daily):'<p>선택일 기존 일별 기록 없음 또는 조회 불가</p>')+'<h3>기존 수동 성과 이력 · 중복 합산하지 않음</h3>'+(history.length?table(history):'<p>선택일 수동 이력 없음 또는 조회 불가</p>');
}
async function checkRevision(){
 try{
  const result=await api('/api/v2/registry/version');
  if(registryRevision===null){registryRevision=result.revision;return;}
  if(result.revision!==registryRevision){
   registryRevision=result.revision;
   // All screens use the same services table, not independently maintained lists.
   await fullRefresh();
   // fullRefresh() also reloads the overview KPI data from the same performance API.
  }
 }catch{} // Keep current data; header already marks disconnected state.
}
async function fullRefresh(){ $('refresh').disabled=true;try{await Promise.all([loadServices(),loadStatus()]);await loadReport()}finally{$('refresh').disabled=false}}
async function syncNow(){const b=$('sync');b.disabled=true;try{const r=await api('/api/v2/sync',{method:'POST',headers:{'content-type':'application/json'},body:'{}'});showMessage(`등록 원장 동기화가 완료됐습니다: ${r.updated}개.`, 'ok');await fullRefresh()}catch(e){showMessage('서버 동기화를 실행하지 못했어요: '+e.message,'error')}finally{b.disabled=false}}
function renderKeywords(data){
 const bid=value=>defined(value)?(data.currencyCode ? number(Number(value)/1000000)+' '+data.currencyCode : number(value)+' micros (계정 통화 미확인)'):'—';
 $('keyword-status').textContent=(data.target==='KR'?'한국 · 한국어':'미국 · 영어')+' · Google Ads 키워드 플래너 · '+new Date(data.fetchedAt).toLocaleString('ko-KR');
 $('keyword-results').innerHTML=data.results.length?'<div class="table-scroller"><table><thead><tr><th>키워드</th><th>월평균</th><th>광고 경쟁도</th><th>페이지 상단 입찰가 (하단~상단)</th><th>월별 검색량</th></tr></thead><tbody>'+
  data.results.map(({keyword,closeVariants,metrics})=>{
   const months=metrics?.monthlySearchVolumes||[];
   const labels={JANUARY:'01',FEBRUARY:'02',MARCH:'03',APRIL:'04',MAY:'05',JUNE:'06',JULY:'07',AUGUST:'08',SEPTEMBER:'09',OCTOBER:'10',NOVEMBER:'11',DECEMBER:'12'};
   return '<tr><td>'+esc(keyword)+(closeVariants.length?'<br><small>유사어: '+esc(closeVariants.join(', '))+'</small>':'')+'</td><td>'+number(metrics?.avgMonthlySearches)+'</td><td>'+esc(metrics?.competition??'—')+(defined(metrics?.competitionIndex)?' ('+number(metrics.competitionIndex)+')':'')+'</td><td>'+esc(bid(metrics?.lowTopOfPageBidMicros))+' ~ '+esc(bid(metrics?.highTopOfPageBidMicros))+'</td><td>'+(months.length?'<details><summary>월별 보기</summary>'+months.map(m=>esc(m.year+'-'+(labels[m.month]??m.month))+': '+number(m.monthlySearches)).join('<br>')+'</details>':'—')+'</td></tr>';
  }).join('')+'</tbody></table></div>':'<p>Google에서 반환한 키워드가 없습니다.</p>';
}
$('keyword-accounts').onclick=async()=>{
 const button=$('keyword-accounts');
 button.disabled=true;
 try{
  const {accounts}=await api('/api/v2/google/keywords');
  $('keyword-account-list').replaceChildren(...accounts.map(id=>Object.assign(document.createElement('option'),{value:id})));
  if(accounts.length===1)$('keyword-account').value=accounts[0];
  $('keyword-status').textContent=accounts.length?'계정 입력란에서 Google Ads 계정을 선택하세요.':'직접 접근 가능한 Google Ads 계정이 없습니다.';
 }catch(e){$('keyword-status').textContent='Google Ads 계정 조회 실패 · '+e.message;}
 finally{button.disabled=false;}
};
$('keyword-form').onsubmit=async event=>{
 event.preventDefault();
 $('keyword-submit').disabled=true;
 $('keyword-status').textContent='Google Ads에 조회 중…';
 $('keyword-results').replaceChildren();
 try{
  const result=await fetch('/api/v2/google/keywords',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({
    customerId:$('keyword-account').value,loginCustomerId:$('keyword-manager').value,
    target:$('keyword-target').value,mode:$('keyword-mode').value,
    keywords:$('keyword-seeds').value.split('\n').map(word=>word.trim()).filter(Boolean),
  })});
  const data=await result.json();
  if(!result.ok)throw Error([data.googleCode||data.error,data.httpStatus,data.requestId].filter(Boolean).join(' · '));
  renderKeywords(data);
 }catch(e){$('keyword-status').textContent='키워드 조회 실패 · '+e.message;}
 finally{$('keyword-submit').disabled=false;}
};

for(const el of document.querySelectorAll('[data-page]'))el.addEventListener('click',e=>{e.preventDefault();navigate(el.dataset.page)});
$('google-sync').onclick=async()=>{const b=$('google-sync');b.disabled=true;try{const r=await api('/api/v2/google/sync',{method:'POST',headers:{'content-type':'application/json'},body:'{}'});showMessage('Google 자료 수집: 검색 '+r.gsc.status+' · 광고 '+r.adsense.status);await fullRefresh()}catch(e){showMessage('Google 자료 수집 실패: '+e.message,'error')}finally{b.disabled=false}};
$('mobile-menu').onclick=()=>$('sidebar').classList.toggle('open');$('refresh').onclick=fullRefresh;$('sync').onclick=syncNow;$('load-performance').onclick=loadReport;$('sources-refresh').onclick=loadStatus;$('filter-input').oninput=rowServices;$('filter-kind').onchange=rowServices;
$('report-date').value=new Date().toLocaleDateString('en-CA',{timeZone:'Asia/Seoul'});
const target=location.hash.replace('#','');navigate(Object.hasOwn(pageTitles,target)?target:'overview');overview();rowServices();rowPerformance();fullRefresh();checkRevision();setInterval(()=>{if(document.visibilityState==='visible')checkRevision()},5000);setInterval(()=>{if(document.visibilityState==='visible')fullRefresh()},60000);
})();
