# 작은도구함: 일반 ChatGPT 운영 안내

**2026-11-10 전체 검수 인수인계:** [FLEET-AUDIT-2026-11-10.md](FLEET-AUDIT-2026-11-10.md)에 웹앱별 실제 URL·검사 범위·원천·수정 커밋·Actions·미완료가 있습니다. [기계 판독 결과](../site-factory/ops/fleet-audit-20261110.json)도 함께 읽습니다. Work 로컬 파일·브라우저 세션·대화 기억을 요구하지 않습니다. 기존 성공 검사는 재사용하고 토큰 갱신 근거 없는 Worker 401은 반복하지 않습니다.

**먼저 [CURRENT-STATE.md](CURRENT-STATE.md)를 읽습니다. 이 파일은 실행 설명이며 현재 권한·차단 상태는 CURRENT-STATE.md가 우선합니다.**

운영 주소는 https://adminivo.com/next/ 입니다. 저장소는 ghfmf1-coder/my-daily-life 입니다.
구형 관제센터로 되돌리거나 새 관제센터를 생성하지 않습니다.

## 일반 대화에서 시작할 요청

```text
ghfmf1-coder/my-daily-life 저장소의 docs/CHATGPT-OPERATIONS.md를 읽고,
work-registry-readonly-audit.yml의 최신 실행 결과를 확인해.
필요하면 최신 main 실행의 check 작업을 다시 실행하고 완료된 로그를 읽어.
운영 서비스 수, 신규 사이트 누락, 중복, 동기화 오류,
Google 소유권·검색 성과·사이트맵·홈페이지 색인 보고서를 구분해서 보고해.
자료가 없는 항목을 0이나 완료로 바꾸지 마.
```

## 조회 및 재실행

- 워크플로: .github/workflows/work-registry-readonly-audit.yml
- 이름: Read-only verify Work registry coverage
- Actions: https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/work-registry-readonly-audit.yml
- GitHub 연결의 fetch로 저장소 Actions runs를 조회하고, 최신 main 커밋의 해당 실행을 선택합니다.
- fetch_workflow_run_jobs로 check 작업 ID를 구한 뒤 rerun_workflow_job으로 재실행합니다.
- fetch_workflow_job_logs로 완료 로그를 읽습니다. 일부 메타데이터가 갱신되지 않으면 완료된 로그와 GitHub 실행 화면을 함께 확인합니다.
- 연결에 실행 도구가 없으면 위 Actions 화면의 Run workflow 또는 Re-run jobs를 사용합니다. Work 브라우저는 필수 조건이 아닙니다.
- 오래된 커밋의 실행을 반복하지 않습니다. 과거 버전에는 현재 Google 조회 단계가 없을 수 있습니다.

## 서버가 실행하는 작업

- 기존 Cloudflare Worker의 분당 원장 동기화를 유지합니다.
- 기존 Worker의 Google 보고서 수집 Cron을 유지합니다.
- GitHub 원장 검증은 UTC 매 6시간 37분 및 지정 배포 워크플로 완료 후 실행합니다. GitHub 예약 실행은 지연될 수 있습니다.
- 성공한 production Pages 프로젝트를 API에서 페이지별로 수집하고 실제 D1 서비스 원장과 비교합니다. 관리용 프로젝트는 기존 제외 목록을 따릅니다.
- 고정 신규 사이트 목록 검사와 함께 향후 발견되는 production 프로젝트도 대조합니다.
- 검증 워크플로는 D1에 INSERT/UPDATE/DELETE를 수행하지 않습니다. 누락을 발견했다고 DB에 임의로 추가하지 않습니다. 기존 원장 동기화가 담당합니다.
- 카탈로그 연결 실패 시 기존 Worker가 원장을 보존하고 동기화 오류를 기록합니다. 오류를 숨기지 않습니다.

## 인증

- GitHub Secret CLOUDFLARE_D1_READ_TOKEN: 해당 Cloudflare 계정의 D1 Read 전용입니다.
- 기존 CLOUDFLARE_API_TOKEN: 읽기 감사에서는 Pages 목록 조회, 승인된 배포·Google setup에서는 기존 Pages 배포에 사용합니다. D1 권한을 추가하거나 권한을 확대하지 않습니다.
- CLOUDFLARE_ACCOUNT_ID: 기존 값을 유지합니다.
- Google OAuth refresh token과 client secret은 기존 Supabase 내부에 유지합니다.
- Google 조회는 GitHub OIDC로 인증합니다. issuer·audience·숫자 저장소 ID·소유자 ID·main ref·워크플로 경로·허용 이벤트·시간·RSA 서명을 검증합니다.
- 감사와 설정의 OIDC audience·workflow_ref는 각각 구분합니다. 설정 워크플로만 공개 인증 태그 커밋에 필요한 contents: write를 가집니다.
- 새 장기 Google 비밀키, 관리자 브라우저 쿠키, OAuth token을 GitHub에 복사하지 않습니다.
- 읽기 감사의 GitHub 권한은 contents: read와 id-token: write입니다. 저장소 쓰기·이슈 쓰기 권한을 부여하지 않습니다.
- reporting-github-data 경로는 조회만 허용합니다. 원장 변경, OAuth 시작, SNS 발행 기능을 제공하지 않습니다.

## 로그 해석

- ACTIVE_LEDGER_SERVICE_COUNT: archived 시험 항목을 제외한 원장 서비스 수
- PUBLIC_SERVICE: 공개 URL·Cloudflare 프로젝트·원장 상태
- deployed_not_listed: 원장 등록됨, 공개 도구 디렉터리에는 미등록. 원장 누락이나 Google 미색인을 뜻하지 않음
- MISSING_PROJECT_NAMES: 성공한 production 프로젝트 중 원장에 연결되지 않은 목록
- DUPLICATE_CANONICAL_URLS / DUPLICATE_SERVICE_IDS: 중복 검사
- SYNC_SOURCE_STATUS / SYNC_STALE_OR_ERROR_SOURCES: 원장·Google 수집 상태와 지연
- GSC_STORED_PAGE_METRICS: D1에 이미 보관된 자료
- GOOGLE_LIVE_OAUTH_AND_SITES_API: 이번 실행의 Google 인증과 속성 API 실제 조회
- GOOGLE_SITE_AUDIT: URL별 접근 가능한 속성·사이트맵 처리·URL Inspection 응답
- GOOGLE_LIVE_PAGE_METRICS: 이번 실행에서 조회한 확정 검색 자료. 출력된 기간을 반드시 함께 확인
- not_in_accessible_properties: 현재 Google 계정에서 해당 URL을 포함하는 인증된 속성을 조회할 수 없음. 사이트 미색인 확정이 아님
- sitemaps query_failed: 조회 실패. entries가 비었다고 미제출 확정하지 않음
- sitemaps status=ok, entries=[]: 해당 속성에서 API가 반환한 같은 호스트의 사이트맵 없음. 다른 속성·교차 호스트 제출 여부까지 부인하지 않음
- index status=ok: supplied URL의 Google 색인 버전 보고서. 홈페이지 결과를 전체 사이트 색인으로 확대하지 않음
- sitemapSubmission=not_attempted_by_readonly_audit_endpoint: 해당 읽기 감사 경로는 제출 작업을 수행하지 않았음. 별도 setup 로그로 실제 제출을 확인
- naver=not_connected_to_this_bridge: 이 경로는 네이버 계정 상태를 조회하지 못함
- 검색 자료 없음은 클릭·노출 0 확정 또는 미색인 확정이 아님

## 오류별 대응

- AUTH_BLOCKED: Secret 누락 또는 읽기 토큰 비활성. 비밀값을 채팅에 요구하지 않고 사용자에게 GitHub Secret 교체만 요청
- D1 HTTP 401/403: 계정 범위·D1 Read 권한·토큰 만료 확인. Pages 토큰 권한 확대 금지
- PAGES_INVENTORY_HTTP: Pages 목록 조회 권한과 기존 배포 토큰 상태 확인
- REGISTRY_SYNC_NOT_COMPLETE: 원장 동기화 상태와 기존 Worker 소스를 확인. 정상 동기화 후 같은 검증을 재실행
- github_identity_rejected: 워크플로 경로·main ref·OIDC 권한·audience 확인. 인증 검사를 끄지 않음
- GOOGLE_BRIDGE_HTTP_503: 기존 Google refresh 실패 여부 확인. 기존 연결 삭제 없이 필요한 경우만 재인증
- GOOGLE_PROPERTY_ACCESS_MISSING: 기존 Google 계정에서 해당 사이트 속성과 소유권 인증을 확인. 새로운 OAuth 연결을 먼저 만들지 않음
- 사이트맵 제출: 최초 인증은 webmasters.readonly였으나 이후 사용자 재동의로 관리·신규 소유권 확인 권한이 실제 승인됐습니다. 최신 capability 결과를 확인합니다. 제출에는 webmasters 권한과 해당 속성 접근 권한이 필요합니다. 안전한 재동의 또는 Search Console 공식 UI 제출이 필요하며 실제 응답 확인 전 제출 완료로 표시하지 않습니다.
- 네이버: 기존 서치어드바이저 계정의 등록·소유확인·제출 상태를 공식 화면에서 확인해야 합니다. API 조회 근거 없이 연결·색인을 완료로 표시하지 않습니다.

## 보존 및 운영 범위

D1 원장·성과 기록·방문 통계·기존 OAuth 연결을 삭제하거나 초기화하지 않습니다.
추가 유료 서비스를 도입하지 않았습니다.
자동화는 GitHub Actions와 기존 Cloudflare/Supabase 서비스에서 실행되며 ChatGPT 대화가 계속 열려 있을 필요가 없습니다.
일반 ChatGPT의 도구 제공 범위와 호출 권한은 실제 그 대화에서 확인합니다. 이 문서는 모든 채팅에 동일 도구가 있다고 보장하지 않습니다.

## Google 소유권·사이트맵 설정 실행

- 워크플로: .github/workflows/toolbox-google-setup.yml
- 이름: Toolbox Google ownership and sitemap setup
- 실행 화면: https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/toolbox-google-setup.yml
- 수동 실행, UTC 매 6시간 47분, 지정 배포 완료 후 실행합니다. GitHub 예약 실행은 지연될 수 있습니다.
- Plus에서 재실행 도구가 없거나 현재 run이 이미 끝난 경우, search-setup-request.json의 requestId를 새로운 작업 식별자로 변경하여 main에 저장하면 실행됩니다. 이 파일의 본문은 임의 명령이나 URL 실행 입력으로 사용하지 않습니다.
- 드라이버는 실제 D1 원장에서 공개 사이트 루트를 수집하고, Google에서 접근 가능한 속성을 확인합니다.
- 신규 사이트는 META 인증 태그를 발급받아 승인된 기존 소스의 index.html에 추가합니다. 기존 인증 태그와 본문을 제거하지 않습니다.
- 변경한 공개 HTML만 커밋하고 기존 Pages 프로젝트에 배포합니다. 새 프로젝트를 만들지 않습니다.
- 이미 태그가 운영 화면에서 확인되면 불필요한 재배포를 생략합니다.
- 실제 태그를 조회한 뒤 Google 소유권 확인·Search Console 속성 추가를 요청합니다. 기존 소유자를 삭제하는 API는 사용하지 않습니다.
- 실제 운영 sitemap.xml을 XML로 확인하고, Google 목록에 이미 있으면 제출을 반복하지 않습니다.
- 로그는 GOOGLE_SETUP_TOKEN / SOURCE / DEPLOY / VERIFY / SITEMAP을 구분합니다.
- serviceDisabled=true는 Google Cloud의 API 사용 설정 문제입니다. OAuth 재동의를 반복하지 않습니다.
- activationUrl은 Google이 반환한 공식 console 호스트와 Site Verification API 경로를 서버에서 검증한 경우만 제공합니다.
- attention 항목 수는 사이트 수가 아닙니다. 동일 사이트의 인증 오류·사이트맵 접근 오류가 별도 항목일 수 있습니다.
- 실패 실행도 결과 JSON artifact를 보존합니다. 실패한 URL을 성공으로 표시하지 않습니다.
- source mapping 누락이나 배포 오류는 소스/운영 상태 확인 후 재실행합니다. 원장 삭제나 새 관제센터 생성으로 해결하지 않습니다.
- setup 완료 뒤 읽기 감사가 실행되므로 Google 속성·사이트맵·색인 보고서를 다시 확인합니다.

## 일시정지와 재개

- 서버 setup 경로는 search-setup-request.json의 paused가 정확히 false일 때만 쓰기를 허용합니다. true 또는 조회 실패는 차단합니다.
- 평상시 paused:false와 활성 reconcile job을 유지합니다. requestId만 갱신하면 Plus의 GitHub 파일 쓰기로 재실행할 수 있습니다.
- 사용자가 중지를 요청하면 paused:true를 먼저 저장합니다. 이미 진행 중인 개별 요청은 취소 전 완료될 수 있으므로 실제 로그를 확인합니다.
- 2026-10-23 사용자의 재개 지시로 paused:false, reconcile 활성, cancel-in-progress:false를 복구했습니다.
- Google 429는 공급자 응답의 apiService/apiReasons/quota 필드를 확인합니다. 순차 처리와 제한된 재시도 후에도 실패하면 보류를 오류로 기록하며, 완료된 등록을 삭제하지 않습니다.
- 소유권 인증용 재배포도 기존 factory.prepare 빌드를 사용해 생성된 robots.txt·sitemap.xml을 보존합니다.
- 네이버 로그인 쿠키·보안문제 답을 GitHub에 저장하지 않습니다. 현재 Google/GitHub 브리지는 네이버 계정 조회를 제공하지 않으므로 네이버 실시간 상태는 공식 인증 화면 확인이 별도로 필요합니다.

## 네이버: 일반 Plus에서 조회·재실행

- 최신 파일 site-factory/ops/naver-search-result.json을 GitHub 연결로 읽습니다. checkedAt과 각 사이트의 결과를 함께 보고합니다.
- site-factory/ops/naver-search-request.json의 requestId를 새 값으로 main에 저장하면 재실행합니다. 요청 파일은 임의 URL·명령 입력으로 사용하지 않습니다.
- .github/workflows/toolbox-naver-search.yml은 기존 Google setup 후와 UTC 매 6시간 17분에 실행합니다. 네이버 계정 로그인 없이 공식 IndexNow 호출을 수행합니다.
- 새 D1 사이트를 발견하면 승인된 기존 소스를 찾아 공개 파일 증명을 배포하고 운영 사이트맵의 같은 호스트 공개 URL만 전송합니다. 비공개 admin/app/api URL, 외부 호스트, query/fragment·자격정보 URL은 제외합니다.
- 공급자 200은 수신 성공, 202는 키 확인 대기, 422는 URL/키 정보 불일치이며 실제 응답 전 성공으로 표시하지 않습니다. 단일 URL은 공식 GET 경로, 여러 URL은 POST 경로를 사용합니다.
- site-factory/ops/naver-public-sites.json은 공개 사이트 증명 자료 및 계정 상태의 마지막 검증 기록입니다. private token이나 로그인 세션이 아닙니다.
- consoleStatus=ownership_pending 또는 not_registered를 IndexNow 성공 때문에 verified로 바꾸지 않습니다. 계정 사이트맵 제출 상태도 마찬가지입니다.
- 계정의 신규 소유확인에서 실제 자동등록 방지 CAPTCHA가 표시됐습니다. 무인 계정 등록/제출까지 완료됐다고 주장하지 않으며 보안절차를 우회하지 않습니다.
- 일반 Plus의 GitHub 연결로 자동 결과 조회와 요청 파일 저장이 가능하도록 구성했습니다. Work 세션·브라우저 쿠키를 자동 실행 필수 조건으로 사용하지 않습니다. 해당 채팅의 GitHub 쓰기 도구 제공 여부는 실제 권한을 확인합니다.

```text
ghfmf1-coder/my-daily-life의 AGENTS.md, docs/CURRENT-STATE.md를 읽어.
site-factory/ops/naver-search-result.json과 최신 Google 감사 결과를 확인해.
필요하면 naver-search-request.json의 requestId를 새 값으로 저장해 재실행해.
Google 소유권·사이트맵·색인, 네이버 계정 소유확인·사이트맵 제출·IndexNow 수신을 구분해 보고해.
```

## 알림 언어

사용자가 요청한 언어 대상은 ChatGPT 자체의 알림창입니다. 직접 작성하는 대화·질문·작업 안내는 한국어를 사용합니다. 이 요청을 GitHub 알림이나 사이트 언어 변경으로 확대하지 않습니다. ChatGPT 앱의 고정 UI 문구를 이 저장소 설정으로 변경할 수 있다고 주장하지 않습니다. 잘못 변경한 GitHub 워크플로 표시는 원래대로 복구했습니다.

네이버 계정 상태는 최신 CURRENT-STATE.md와 naver-public-sites.json의 consoleCheckedAt을 확인합니다. IndexNow 수신 성공 때문에 보안문자 대기를 자동 완료로 바꾸지 않습니다.

## 네이버 수동 소유확인 제외 — 2026-10-23 사용자 결정

사용자 지시로 사이트마다 네이버 계정 소유확인·보안문자를 처리하는 작업과 그에 종속된 계정 사이트맵 수동 제출을 기본 운영 범위에서 제외합니다. 이를 미해결 장애나 필수 후속 작업으로 취급하거나 자동으로 재개하지 않습니다. 사용자가 별도로 요청할 때만 진행합니다.

기존 등록·소유확인·제출 기록과 공개 인증 태그는 보존합니다. consoleStatus/sitemapStatus의 미완료 상태를 완료로 바꾸지 않습니다. 기존 Google 자동 소유확인·사이트맵 제출, D1 동기화, 네이버 공개 사이트맵·robots 안내·공식 IndexNow 수집 알림은 유지합니다. 네이버 계정 보고서가 없는 사이트의 노출·클릭은 확인 불가이며 0으로 표시하지 않습니다.

소유확인은 검색 노출의 필수 조건이 아닙니다. 검색과 무관하다는 뜻은 아니며, 등록/소유확인은 관리 보고서와 수집 관리에 쓰입니다. IndexNow 수신도 실제 색인·노출을 보장하지 않습니다. 공식 근거: 네이버 서치어드바이저 「사이트 등록 및 소유확인」 https://searchadvisor.naver.com/guide/faq-start-register (문서 발표 연도 미표기, 2026-10-23 확인).

최신 실제 추가 검증: tb-audio-quality.pages.dev 및 tb-camera-lens-check.pages.dev 소유확인과 sitemap.xml 제출을 확인해 커밋 96227359ff5b89417c2081217f07c052a05d137c에 저장했습니다. 이전 절의 대기/실패 기록은 당시 이력이며 최신 사이트별 상태는 naver-public-sites.json을 따릅니다. 다음 tb-card-grading-lab.pages.dev 보안문자 단계에서 수동 등록 작업을 중단했습니다.

## 관제센터 통계 복구 후속 운영

통계 복구의 현재 배포/차단 상태는 docs/STATISTICS-REPAIR-2026-10-23.md와 site-factory/ops/statistics-repair-result.json을 먼저 확인합니다. 원천 대조 성공과 운영 UI 반영을 구분합니다. 관제센터 Worker만 재배포하는 워크플로는 .github/workflows/toolbox-admin-worker.yml이며 기존 Worker 바인딩/비밀/경로를 보존합니다. 별도 CLOUDFLARE_WORKER_DEPLOY_TOKEN이 필요하고 Pages 토큰을 확장하거나 D1 쓰기 권한을 추가하지 않습니다. 기존 Pages 배포 토큰은 실제 Workers API 403을 반환했습니다. 기존 tb-toolbox-admin-rebuild 하나로 범위를 제한한 Workers Editor 전용 토큰을 GitHub Actions Secret에 저장한 뒤 최신 main 실행을 재실행합니다. 비밀값을 채팅/문서에 붙이지 않습니다. 배포 후 기존 Cloudflare Access 로그인으로 /next/와 날짜별 성과 API·모바일 표시를 검증해야 완료입니다.

배포는 Cloudflare 공식 Replace Worker Script Content API로 코드만 교체하고 설정/바인딩을 수정하지 않습니다. 공식 2026년 Workers 권한 안내에 따라 기존 Worker 하나에 한정한 Editor 역할이면 충분하며 D1·KV·라우트 권한을 추가하지 않습니다. 참고: https://developers.cloudflare.com/workers/authorization/workers/

## Google Ads 키워드 시장조사

- 운영 관제센터의 [키워드 시장조사](https://adminivo.com/next/#keywords)에서 Cloudflare Access로 로그인합니다. 연결 계정 목록에서 고객 ID를 선택합니다. 관리자 계정(MCC)을 통해서만 접근 가능한 하위 계정은 하위 고객 ID와 관리자 고객 ID를 각각 입력합니다. Google 계정에 이미 부여된 읽기 권한을 사용합니다.
- 한국·한국어 또는 미국·영어를 선택합니다. 입력 키워드 검색량은 Google Ads v26 `GenerateKeywordHistoricalMetrics`, 연관 키워드는 `GenerateKeywordIdeas`로 조회합니다. 국가 간 비교는 국가별로 따로 실행합니다. 결과에는 Google Search 네트워크, 국가·언어, 월평균, 반환된 월별 검색량, 광고 경쟁도와 지수, 페이지 상단 입찰가 범위, 계정 통화가 적용됩니다. 입찰가는 계정 통화 기준이며 통화 조회 실패 시 micros로 표시됩니다.
- Google이 유사어를 합산할 수 있습니다. 빈 값이나 누락된 달은 미제공으로 처리합니다. 광고 경쟁도는 Google Ads 지표입니다. Google Ads가 반환한 과거 집계치로 표기합니다. 월별 데이터는 Google의 기본 최근 12개월 요청이며, 응답이 그보다 짧을 수 있습니다.
- 2026년 Google Ads API 변경으로 개발자 토큰은 필요하지 않습니다. 기존 OAuth 클라이언트가 속한 Google Cloud 프로젝트의 **Basic 또는 Standard** 접근과 키워드 연구 허용 범위가 필요합니다. Explorer는 `KeywordPlanIdeaService`를 사용할 수 없습니다. 계정에 대한 Google Ads 사용자 권한도 필요합니다. [Google 공식 접근 등급](https://developers.google.com/google-ads/api/docs/api-policy/access-levels) · [Google 공식 개발자 토큰 정책](https://developers.google.com/google-ads/api/docs/api-policy/developer-token)
- GitHub Actions의 [기존 읽기 감사](https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/work-registry-readonly-audit.yml)를 수동 실행하면 고정 샘플의 한국·미국 실호출 상태를 읽을 수 있습니다. 기존 GitHub OIDC 인증으로만 호출하며 공개 로그는 지표 존재 여부, 오류 코드, 요청 ID만 남깁니다. 광고 계정 ID·인증 정보·원본 지표·사용자 입력은 로그에 넣지 않습니다. 직접 접근 가능한 활성 운영 광고 계정이 하나이거나 그중 아브레다로 식별된 계정이 하나일 때 자동 점검합니다. 후보가 여럿이거나 MCC 하위 계정을 선택해야 하면 관제센터에서 직접 선택합니다.
- Plus의 기존 GitHub 연결은 공개 고정 점검 결과와 운영 문서를 읽는 데 사용합니다. 최신 일반 Plus 세션의 실제 API 호출 가능 여부는 그 세션에서 따로 검증합니다. 개인 Plus의 기존 GitHub 읽기 연결만으로 임의의 Google Ads 요청을 실행할 수 없고 새 개인용 Custom GPT 생성과 맞춤 MCP 연결에도 제품 제약이 있습니다. 현재 사용 경로는 Cloudflare Access 관제센터에서 조회하고 필요한 결과를 일반 ChatGPT에 전달하는 방식입니다. [OpenAI GitHub 연결](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt) · [OpenAI 맞춤 MCP 지원 범위](https://help.openai.com/en/articles/12584461-connecting-custom-mcp-servers-in-chatgpt)

## 아브레다 신규 콘텐츠 등록 및 배포

1. GitHub 연결로 최신 `main`의 SHA와 각 등록 경로를 읽고, 고유한 `content/...` 브랜치를 그 SHA에서 생성한다. 기존 서비스와 이름·slug·실제 기능을 비교하고 현재 저장소의 기사와 중복되는 내용·이미지가 있는지 확인한다.
2. 일괄 쓰기가 가능한 연결에서는 최신 **대상 브랜치**의 커밋과 tree SHA를 읽고, 그 tree를 기반으로 추가·수정 파일을 한 트리에 등록한다. 새 커밋의 부모는 그 대상 브랜치의 현재 SHA다. ref 갱신에는 현재 SHA를 `expected_sha`로 제공하고 `force:false`를 사용한다. 동시 변경으로 실패하면 새 tip과 변경 내용을 다시 읽고 충돌을 검토한 뒤 그 tip에서 다시 커밋한다. `main`이 앞서 갔다면 PR에서 병합 가능성을 검사하거나, 최신 `main`에서 새 브랜치를 분기해 검토된 변경만 적용한다. 기존 브랜치에 다른 이력으로 만든 커밋을 강제로 연결하지 않는다.
3. 웹앱은 `site-factory/sites/<slug>/site.json`, `public/index.html`, `public/en/index.html`과 필요한 에셋을 등록한다. `project: tb-<slug>`, `deploy_mode: hub_only`, `locales: ["ko","en"]`을 사용하고 `title`과 `title_en`에 시장별 실제 기능을 적는다. 기존 제목은 `site-factory/scripts/search_titles.py`의 등록을 따른다. 새 웹앱의 한영 카드와 제목은 개별 `site.json`에서 생성된다. 사용 가이드가 필요한 도구에서 `blog_required: true`를 쓰는 경우 같은 디렉터리에 검토된 `blog.json`을 둔다.
4. 정보성 블로그는 `site-factory/content/blog/<slug>.json`에 한영 본문·정식 출처를 등록한다. 언어별 소재가 다르면 정보성 `independent_locales: true`와 각 언어의 출처 `locale`을 사용한다. 각 언어에 실제 원고를 작성한다. 사진은 선택 사항이며 필요할 때만 파일 안의 `media.photos.ko` 또는 `media.photos.en`에 실제 사진·원본 출처·대체 텍스트·캡션을 기록한다. 기사별 독립적인 원고, slug, 이미지 배치와 사용 권한을 검토한다.
5. 검수 전 웹앱은 `approved:false`, 블로그는 `status:"draft"`를 사용한다. 공개 승인 시 `approved:true`와 `status:"reviewed"`를 사용한다. 웹앱 통계 연결을 위해 같은 커밋의 `site-factory/ops/visit-sites.json`에 `siteId: tb-<slug>` 및 `url: https://abreda.com/tools/<slug>/`을 추가한다. 기존 Supabase 수집기는 이 파일을 읽고 최초 정상 방문에서 등록을 처리한다. GA4는 기존 허브의 동의 및 측정 설정을 사용한다.
6. PR을 열어 GitHub Actions의 테스트 결과를 확인하고 검수·승인된 변경만 병합한다. 병합 후 [Toolbox approved-site auto-deploy](https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/toolbox-pages.yml)의 최신 `main` 실행에서 checks와 deploy 성공을 확인한다. 운영 한영 URL과 사이트맵, 목록 링크, canonical, 통계 스크립트, Supabase dry-run 결과를 확인한다. dry-run은 실제 방문 기록을 만들지 않는다.
7. 현재 일반 ChatGPT 대화에 조회만 제공되면 그 대화에서 파일 업로드·병합·재실행은 할 수 없다. GitHub 화면에서 필요한 쓰기나 Actions 실행을 이어갈 수 있다. 세션이 중간에 끝나면 마지막 확인 브랜치·커밋·PR·실행 ID에서 재개한다. 작성 완료, 커밋, 병합, Actions 완료, 운영 URL 확인은 각각 증거가 있을 때만 완료로 기록한다.
