# 2026-12-13 09:49 KST 아브레다 검수 후속 조치

- [도구 공통 메뉴 및 가이드 연결](../site-factory/scripts/hub_review.py)을 운영 허브에만 적용. 한영 도구 272개, 가이드 66개에 관련 도구 추가, 전체 사이트맵 562개 주소 보존. 검색 설명 중복을 빌드에서 제거. 지역별 내용이 다른 글은 대응 번역 링크가 있을 때만 본문 간 이동.
- [모바일 검사](../site-factory/tests/abreda-mobile-quality.mjs) 로컬 Chromium 320px 및 390px에서 각각 562개 구조 검사와 62개 기능 검사 통과. 외부 리소스 제외. 실기기 및 [배포 결과](https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/toolbox-pages.yml)는 별도 확인.
- [선택적 통계](../site-factory/scripts/ga4-consent.js) 동의한 경우에만 guide_tool_click과 최초 조작 tool_start 추가, tool_complete는 성공 분기에서만 발행. 완료 신호 구현 84종. 미계측 도구 이용을 실패로 해석하지 않음. 실제 GA4 수신, 검색 및 매출 변화 미확인.

# 2026-12-12 15:05 KST 검색 유입 도구 후속 확인

- [운영 점검](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48938588908)에서 사이트 115개와 브라우저 10건 통과. GA4 디버그 요청 수신 확인은 개별 도구 전체의 완료 이벤트를 보증하지 않음.
- 검색 설명 수정 대상 22개에서 성공 신호 누락을 확인해 기존 동의 기반 수집기에 연결. 입력 데이터는 이벤트에 넣지 않음. 입력 변경 시 이전 결과와 다운로드를 비우며 독서 시간 계산기에도 동일한 초기화 적용. Chromium 빌드 검사에서 한영 46개 화면의 성공, 변경, 초기화 및 이벤트 검증. 정기 모바일 검사에도 추가.
- [색인 현황](https://search.google.com/search-console/index?resource_id=sc-domain%3Aabreda.com)은 Google의 후속 처리 대상. 기존 요청을 중복 제출하지 않음.

# 2026-12-12 운영 후속 검사
- [허브 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48938199729) 성공. [운영 전체 검사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48938233030) 562개 실패·깨진 링크·이미지 오류 없음. 14:52 KST [점검](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48938232938) 115개 사이트 모두 통과. 한영 상품 이미지 도구의 이전 pages.dev 주소에서 운영 주소로 HTTP 301 확인 후 Google 우선 크롤링 요청 2건 접수. 색인 완료는 별도 확인.
- JSONL 한국어 화면에서 영어 성공 문자열을 찾던 통계 검사 오류를 수정. 운영 HTML로 정상·오류 입력을 구분하고 동의 후 이벤트 대기열 확인. 실제 GA4 응답은 다음 브라우저 점검 결과를 기준으로 판단.

# 2026-12-12 아브레다 검색 및 통계 검증

- 14:42 KST 기준 [PR 51](https://github.com/ghfmf1-coder/my-daily-life/pull/51)의 한국어 설명 22건만 최신 main에 대조 적용. [점검 원본](https://github.com/ghfmf1-coder/my-daily-life/commit/593a93f8c58ce21c96512dcbec20e24ba1610cd1). 영문 패스키·CSV 가이드와 독서 시간 계산기의 탐색 문구 및 상품 이미지 검사 안내와 관련 도구 링크 수정.
- [Search Console](https://search.google.com/search-console/index?resource_id=sc-domain%3Aabreda.com) 12월 7일 기준 색인 229, 발견 후 대기 69, 크롤링 후 제외 15, Google 대표 URL 불일치 2. Cloudflare 이메일 보호 경로 차단 유지. 12월 11일 사이트맵 처리 성공과 개별 색인 여부는 다름.
- 배포 전 생성본 562개 URL의 대표 주소·색인 허용·동의 기반 GA4 로더 및 측정 ID 확인. 별도 탭의 선택 변경 동기화와 독서 계산 완료 이벤트 추가. 브라우저 통계 거부·자동화 제외 유지. 검색 순위 및 색인 변경과 GA4 실제 수집량은 이후 원천 보고서에서 확인해야 함.

- 14:48 KST [통합](https://github.com/ghfmf1-coder/my-daily-life/commit/1bb5f5721e4431fc83967ccd0f928014d97ffccd) 후 [패스키 삭제 절차 보강 및 허브 배포 검사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48938053992). 로컬 Python 126건 통과. 후속 빌드에서 기존 기본 도구에도 한·영 관련 링크를 적용하고, 양쪽 이동 대상과 사이트맵 등재를 검사함. Chromium 360px에서 독서 계산·오류 처리, 상품 이미지 검사 결과 및 영문 가이드 확인.

# 2026-12-08 아브레다 사용성·편집 후속 개선

- 기존 [운영 모바일 검사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48063210833)의 Chromium 320px 경고 12건과 WebKit 390px 경고 4건에서 지목된 컨트롤을 수정했습니다. 한·영 CSV·JSONL·자막 도구의 파일 선택 영역을 확대했고 Minecraft 색상 입력과 유닉스 결과창 접근성을 보완했습니다.
- 운영 입력 실험에서 유닉스 결과의 줄바꿈과 잘못된 입력 뒤의 이전 결과, JSONL 내부 빈 줄 미검출을 재현했습니다. 한·영 유닉스 및 CSV 빈 행 가이드에 공식 문서와 실행 가능한 예제 파일을 추가했습니다. 홈페이지 AdSense 로더의 데이터 처리 고지를 양쪽 개인정보처리방침에 반영했습니다.
- [운영 내부 링크 검사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/48063210735)에 나온 예제 파일 404의 원인을 허브 경로 중복으로 좁혔습니다. 절대 허브 경로를 보존하고, 통합 테스트가 다운로드 링크의 대상 파일까지 확인하도록 보강했습니다.
- 후속 파일 테스트에서 WebVTT 주석과 큐 식별자가 transcript에 섞이고 숫자뿐인 자막이 빠지는 문제를 확인했습니다. WebVTT의 큐 본문을 분리하도록 고쳤고 JSON Lines 파일에 UTF-8 검사와 BOM 오류 표시를 추가했습니다.
- 변경 소스 미리보기에서 Chromium으로 영향받은 한·영 도구 14개 페이지를 실제 입력으로 검사했습니다. 소스 검사는 전체 문서의 사실 검증이나 Unsplash 사진별 사용 권한을 보증하지 않습니다. 광고 계정 심사 상태, URL별 최신 색인 및 실제 기기 검증은 별도 확인이 필요합니다.

# 2026-12-04 하루한칸 공개 카탈로그 정리

- 2026-12-04 11:29 KST [아브레다 한국어 홈](https://abreda.com/)과 [영어 홈](https://abreda.com/en/)의 HTTP 200 및 하루한칸 실행 링크 제거를 확인했습니다. 공통 홈 카드 생성기에서 종료된 서비스만 제외했습니다. [수정 커밋](https://github.com/ghfmf1-coder/my-daily-life/commit/4dded35ae12aaca8716a0653eae3136428540d05), [허브 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/47251712227) 성공. 종료 안내 페이지, 기존 기록, 데이터베이스 및 다른 프로젝트는 변경하지 않았습니다.

# 2026-11-30 아브레다 대표 URL 복구

- 11:28 KST [Google URL Inspection](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46341080797/job/141592653189)에서 Google은 자막 싱크 도구의 이전 Pages URL을 선택했습니다. 페이지에서 지정한 대표 URL은 아브레다 주소였지만 이전 주소도 HTTP 200으로 응답했습니다. 아브레다 자막 싱크와 단체 주문 합계 URL은 발견 후 미색인 상태이며 검사 응답에는 크롤링 시각 및 선택 대표 URL이 없습니다.
- 이전 운영 주소에 호스트별 영구 리디렉션을 적용하고 대표 주소를 사이트맵, 내부 링크 및 검색엔진 제출 대상으로 사용합니다. 한영 경로, 쿼리, 기존 서비스 ID와 통계 기록을 보존합니다.
- 11:55 KST [Pages 배포 및 운영 브라우저 검사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46342676587), [이전 도구 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46342676614), [관제센터 Worker 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46343951028) 성공. 운영 이전 주소 113개에서 쿼리를 보존하는 HTTP 301을 확인했고, 한영 목적지 108개에서 HTTP 200·canonical·hreflang·noindex 부재를 검증했습니다. 사이트맵은 대표 도메인의 고유 URL 378개입니다. 관제센터 목록은 매칭된 프로젝트를 대표 주소로 표시하며 이전 서비스 ID와 원천 통계 기록을 보존합니다. Google 재크롤링과 실제 색인은 미확인입니다.

# 2026-11-29 한영 계산기와 가이드 운영 배포

- 20:41 KST [PR 34](https://github.com/ghfmf1-coder/my-daily-life/pull/34)와 [PR 35](https://github.com/ghfmf1-coder/my-daily-life/pull/35) 병합 및 [최종 Pages 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46258243669) 확인. 배포 SHA `d9cc581cff132437ba0e336438d9e970e1f83876`. 기존 toolbox-hub와 toolbox-admin 사용. 역사적 기사 건수 검사의 날짜 범위를 11월 27~28일로 바로잡고 최근 기사까지의 사진 중복 및 언어 링크 검사는 유지했습니다.
- Python 88개와 CSV·자막·GA4 동의 검사를 통과했습니다. Chromium에서 한영 계산기 40개 정상·경계·오류 입력, 초기화, 언어 전환과 화면 폭을 확인하고 타일·벽지의 소수 경계 수정을 다시 확인했습니다.
- 운영 80개 페이지 HTTP 200, 각 canonical·상호 hreflang·앱과 가이드 링크, 한영 목록별 20개 및 사이트맵 378개 중 신규 80개 확인. 모든 신규 페이지의 GA4 태그와 앱 사이트 ID 20종의 Supabase dry-run 202를 확인했습니다. 실제 방문 데이터는 생성하지 않았습니다.
- [Google 자동 점검](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46258332060)에서 대표 사이트맵 기존 제출·오류 0을 확인했습니다. [네이버 자동 점검](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46258186882)에서 IndexNow 378개 HTTP 200을 확인했습니다. 실제 색인은 미확인입니다.

# 2026-11-29 콘텐츠 발행 경로 복구

- 19:55 KST GitHub 확인. 기존 `main` 9b697c554451bde9d4fd652595361338d95b21cf와 [초안 커밋](https://github.com/ghfmf1-coder/my-daily-life/commit/f6d68e453ce1bc37a45ae28f6c525832a43d5f45)은 423c3a7ff7081d647b50f8c4f03f18b5b89cc3cf에서 분기했습니다. 강제 갱신을 사용하지 않으며 초안은 운영 배포 대상에서 제외합니다.
- [기존 실패 로그](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46234889283)에서 영문 제목 불일치 13건을 확인했고, 수정이 포함된 `main`에서 Python 회귀 테스트 86개가 통과했습니다.
- 블로그 사진 수량 강제를 제거합니다. 사진 출처와 중복 검사를 유지하고 한영 카드 등록 절차는 [운영 안내](CHATGPT-OPERATIONS.md#아브레다-신규-콘텐츠-등록-및-배포)에 정리했습니다.

- 20:02 KST [PR 33](https://github.com/ghfmf1-coder/my-daily-life/pull/33)의 검증 5개 및 [main 자동 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46254998966) 성공. 배포 SHA `4b74ee7ff06ff338fab86542980ca2f6ff92b828`. Python 87개, CSV·자막·동의 및 Chromium 회귀 통과. 기존 toolbox-hub와 toolbox-admin Pages 프로젝트 사용.
- 운영 한영 블로그와 대표 앱의 HTTP 응답·canonical·통계 태그를 확인했습니다. [운영 사이트맵](https://abreda.com/sitemap.xml)의 고유 URL 298개에 계산기 초안은 없습니다. Supabase 대표 앱 dry-run 202 및 `accepted:false` 확인. 이 세션에서 일반 ChatGPT 대화의 도구 제공 여부와 Cloudflare Access 안쪽의 관제 UI는 확인하지 못했습니다.

# 2026-11-29 제목 기준 통일 및 발행 차단 수정
- 사용자 결정: 별명형 제목 및 이전 제목 고정 기준 폐기. 기능 중심 한영 제목을 검색 의도에 맞춰 작성. 기존 URL·서비스 ID 유지.
- [기존 배포 실패](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46234889283): 86개 테스트 중 영문 이전 명칭과 새 명칭 불일치 13건. 영문 생성기와 기존 테스트를 공통 제목 원장에 연결. 테스트·운영 반영은 후속 실행 결과 확인 필요. 신규 콘텐츠 발행은 아직 미완료.

# 2026-11-29 기존 콘텐츠 및 방문 수집 개선

- [수정 전 운영 감사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46227582991/job/141236051489)에서 CATALOG·GSC 동기화 정상, 공개 원장 누락 없음, 방문 진단에서 기존 도구 10개 HTTP 400을 확인했습니다. 운영 수집기의 `invalid_event` 응답을 직접 재현했습니다. 공개 HTML의 site ID가 방문 수집 manifest와 Supabase 출처 원장에 없어 해당 도구의 정상 이벤트가 거절되는 것이 원인이었습니다.
- 해당 도구 10개를 방문 수집 manifest와 기존 수집기 고정 허용 목록 및 Supabase 출처 원장에 추가했습니다. 운영 `toolbox-public-visit` v6 ACTIVE. 10개 모두 dry-run HTTP 202, `diagnostic:true`, `accepted:false`를 직접 확인했습니다. 기존 site ID 및 통계 이력은 보존했습니다.
- Search Console 페이지별 기록을 바탕으로 기존 Gmail 대용량 첨부와 자막 싱크 글의 한영 제목·설명·첫 문단·오류 대처를 개선했습니다. 검색어별 GSC 조회는 현재 연결에서 확인 불가였습니다. 검색량 검증이 필요한 신규 제작과 Google Ads 설정은 보류합니다. [Cloudflare Pages 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46229879456) 성공. 한영 글 네 페이지의 운영 HTTP 200·canonical·hreflang·제목·설명·첫 문단을 대조했습니다. 운영 사이트맵 298개 고유 URL에 네 주소가 포함됩니다.

- [추가 운영 감사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46229961535/job/141243333533)에서 90개 방문 수집 점검이 통과했습니다. 후속 성과 대조에서 Audio Quality와 Trip Supplies의 기존 Pages URL과 현재 허브 URL이 달라 집계 연결이 누락되는 것을 확인했습니다. 관제센터 성과 집계에서 이 두 공식 경로를 연결하고 기존 서비스 ID와 통계를 유지합니다. [관제센터 Worker 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46230383015) 성공. 로그인된 관제센터 성과 기록에서 두 도구가 공식 허브 URL로 표시되고 30일 집계가 연결되는 것을 확인했습니다. 2026-11-29 실제 원천 행의 세션·페이지뷰 대조 및 회귀 검사 통과. [최종 운영 감사](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46230401569/job/141244726442) 성공, 방문 수집 90개·원천 대조 통과·Google 검색 보고 정상.

# 2026-11-29 Google Ads 키워드 플래너 연동

- Supabase `toolbox-google-ads-oauth` v25 ACTIVE. 기존 Google OAuth 갱신·계정 목록 조회 및 [관제센터 Worker 배포](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46227582915)를 확인했습니다. 운영 화면에 로그인하여 키워드 시장조사 메뉴와 연결된 Ads 계정 목록을 확인했습니다.
- 사용자 선택 계정으로 운영 관제센터에서 실호출했습니다. 한국·한국어 `부가세 계산기`와 미국·영어 `unit price calculator`의 과거 지표 요청을 Google Ads가 모두 HTTP 403 `CUSTOMER_NOT_ENABLED`로 거절했습니다. 월평균·월별 검색량, 연관어, 경쟁도, 입찰가는 미확인입니다.
- Google 공식 [오류 안내](https://developers.google.com/google-ads/api/docs/best-practices/common-errors)상 계정 등록 미완료 또는 비활성화 때 이 응답이 발생합니다. 선택 계정의 구체적 상태와 프로젝트의 Basic/Standard 키워드 연구 허용 여부는 아직 확인되지 않았습니다. [앞선 자동 점검](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/46227582991/job/141236051147)의 HTTP 409는 계정 자동 선택 단계 결과입니다.
- 일반 Plus의 기존 GitHub 읽기 연결을 통한 임의 키워드 직접 호출은 미확인입니다. [사용법과 접근 요건](CHATGPT-OPERATIONS.md#google-ads-키워드-시장조사)

# 2026-11-28 소비자 웹앱·블로그 전체 발행 검증 완료

- PR 29 squash merge e2eb313115a22805cd0d656cfd3aa0cc1dae887d. 1차 2개에 이어 잔여 8개 앱을 공개, 총 10개 한영 앱(20개 URL). 선정 기사 한영 각 10개(정보성 7, 화제성 3) 모두 공개. 기존 앱별 reviewed blog gate 준수를 위해 별도 연계 가이드 한영 각 4개도 발행하여 이번 묶음 전체 28개 기사(1차 4개 포함).
- 최초 테스트는 숫자로 시작하는 신규 기사 slug 2개 때문에 실패. 미발행 주소만 winter-deadline-guide-2026 및 year-end-tax-preparation-2026으로 수정. 후속 5개 PR 검사 모두 success. Python 85개 검사, CSV·자막·동의 회귀 통과. Chromium QA 46101797766: BLOG_BROWSER_SUMMARY failed=0, newPhotoCount=84. PDF_BROWSER_VERIFIED ko/en: 동일 합성 2쪽 스캔 문서 1845907 bytes → 559214 bytes, 출력 PDF 재열기·페이지 수/크기·잘못된 파일 거부 검증. PDF는 이미지 재압축 방식으로 검색 텍스트층과 문서 기능 손실 안내, 20MB/50쪽 및 페이지 픽셀 제한 유지.
- main 배포 46101934650 completed/success, matrix toolbox-hub/toolbox-admin만. 실제 운영 도구 20 URL 및 기사 28 URL 모두 HTTP 200·자기 canonical 확인. 도구 폼 20개와 기사별 본문 사진 3장 확인. 기존/신규 원본 사진 ID 중복 차단, 84개 신규 원본 ID 고유, 기존 2열 모바일 레이아웃 유지. Unsplash 원본 출처/ALT 검수. 사진 픽셀 기반 유사·중복 검사 및 모든 이미지 렌더링 실측은 별도 미실시.
- 실제 sitemap.xml HTTP 200, loc 298개 모두 고유, 이번 묶음 48개 주소 전부 포함. 한국/미국 세금·겨울 마감 기사처럼 독립 주제는 상호 hreflang 제거 및 해당 국가의 공식 출처만 표시. Google setup 46102018138 success: abreda.com 사이트맵 already_submitted, lastDownloaded 2026-11-26, errors/warnings 0. Naver 46102068643 success: abreda.com 298 URL IndexNow HTTP 200 received. 접수/등록과 실제 색인은 별개.
- Supabase public.toolbox_public_site_sources 실제 읽기에서 10개 site_id와 대표 URL 모두 확인. 방문 실적, D1/GSC 최신 동기화 및 신규 검색 색인은 이 배포 검증에서 확정하지 않음. 새 Pages 프로젝트/유료 인프라/Work 사용 없음. 기존 기록 및 다른 서비스 보존.

# 2026-11-27 소비자 웹앱 1차 발행 검증

- PR 28 squash merge: 0175dadd5dda46c976cb3bad6fd301dd1d315bad. 10개 한영 도구 소스, 9개 계산 예제 회귀, PDF 소스 구문 검사. PDF 압축의 실제 문서 처리는 아직 미검증.
- 실제 배포 완료: 단위가격 비교 계산기, 할인쿠폰 실결제 비교기 및 각 한국어·영어 기사 4개. 나머지 8개 도구는 approved=false, reviewed blog gate 유지. 나머지 16개 선정 기사와 각 도구의 연계 가이드·사진 검수는 미완료. 발행 수량을 실제 배포 수와 혼동하지 않음.
- PR 검증 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/45921431343 success, 실제 브라우저 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/45921431298 success, BLOG_BROWSER_SUMMARY failed=0. 최초 빌드 실패는 고유 도구 아이콘 누락, 이후 브라우저 QA 실패는 운영 절대 주소를 미배포 로컬 미리보기에 사용한 문제 및 기존 사진 ALT 5건 길이 부족. 아이콘 추가·미리보기 에셋 경로·ALT 보완 후 재검사 성공. 기존 사진·2열 레이아웃 유지.
- main 자동 배포 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/45921528682 completed/success: 84개 Python 검사 및 기존 JS 회귀 통과, toolbox-hub와 toolbox-admin만 배포. 신규 Pages 프로젝트 없음.
- 실제 운영 8개 URL의 HTTP 200과 자기 canonical, 웹앱 폼, 기사별 3장 본문 사진, 신규 sitemap 항목 확인. 기사 4개 본문에 12개 고유 Unsplash 사진 ID, 기존 blog-media 등록 ID와 중복 없음. 한영별 3~6장과 ID 중복 차단 규칙 신규 적용. 이미지의 의미상 유사성 전체 자동 보증은 아님.
- Supabase public.toolbox_public_site_sources 조회에서 두 신규 site_id 및 운영 URL 확인. 방문 실적과 D1 갱신 및 최신 검색엔진 색인 상태는 미확인. 과거 동기화 오류 해결을 이번 배포로 주장하지 않음.
- 남은 발행 큐와 제한 사항: site-factory/ops/consumer-release-20261127.md. 새 유료 인프라 도입 없음.

# 긴급 복구 진행 기록 — 2026-11-26 KST

- 실제 원천: 지정 실패 실행 45709427833, 45709427293 및 기존 색인 검사 45543084281 재사용.
- 최신 D1 검증 45755069987: CATALOG 2026-11-26T04:24:55.628Z ok, GSC 2026-11-26T00:00:53.006Z ok. 기존 Cron이 재개된 상태를 확인했으며 이번 코드로 동기화를 복구했다고 주장하지 않음. 과거 CATALOG 중단/GSC 오류의 상세 원천은 과거 report_sync 값이 덮어써져 정확한 일시 장애 원인 미확정. Worker 배포는 45543084245 성공이므로 과거 401을 현 장애로 간주하지 않음.
- 위 감사의 후속 Google 검사에서 140초 네트워크 시간 초과. 원장 URL 전체 검사와 전체 보고서를 한 Edge 요청에서 기다리는 구조를 분리: 동일 전체 URL을 12개씩 inspectionOnly로 검사, 보고서는 별도 1회. 실패 기준과 인증 유지.
- 네이버: 통합 전 도메인의 사이트맵은 abreda.com 경로를 가리키는데 구 도메인 키로 처리하여 ValueError. 검증된 domain-routes 매핑과 실제 허브 등록이 일치하는 이전 주소만 alias로 처리. D1/과거 계정 소유확인/접수 기록 보존. 수정 5a7dc6ac40463fe5ed943913666348b00f167dac, 실행 45755235153 completed/success, 기술 실패 0. 추가 실제 요청: abreda.com 250 URL HTTP 200. 접수와 색인은 별개.
- 블로그 88개 운영 기술 검사 통과: HTTP 200, 자기 canonical, 한영 hreflang, robots 허용, sitemap 포함, 목록 내부 링크 존재. 기존 Google 결과: 색인 17, 발견 후 미색인 38, 미발견 33. 미발견/미색인의 Google 내부 원인은 원천 데이터 부재로 확인 불가. 미색인을 기술 장애로 단정하거나 본문을 재작성하지 않음.
- Google 사이트맵 재제출 경로 추가: 기존 setup OIDC와 기존 OAuth 사용. 명시적 요청에만 재제출하고 GET으로 접수 metadata 확인; 통상 이미 제출된 항목은 재사용. Edge v23 ACTIVE. 제출 실실행 결과는 후속 기록 필요.
- 로컬 검사: Naver 회귀 6개, 사이트맵 재제출 정상/실패/인증 회귀, 기존 inspectionOnly·OIDC 회귀, Python 컴파일, diff check 통과. 운영 최종 감사 진행 중.
- 관제센터 /next/는 현재 세션에서 Cloudflare Access 로그인 필요. 로그인 우회/403 반복/통계 삭제/전체 Pages 재배포 없음.

# 최신 배포 장애 복구 — 2026-11-25 KST

- 장애: HTML escape된 작은따옴표를 블로그 회귀 검사가 원문과 비교하여 실패. Google setup/유지보수에는 폐기된 하루한칸이 활성 대상에 남아 있었음.
- 수정: `47d151e152bf2fc29909009c6de672ce58db05a3`, 정상 assertion을 유지하고 `html.escape`로 비교. 전체 Python 및 CSV/자막/GA4 회귀 통과.
- 자동 push 배포: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/45541920125 . 허브만 배포, Wrangler production URL https://6d4ff2ff.tb-toolbox-hub.pages.dev . 실행 completed/success. 운영 246개 경로(블로그 88, 도구 한영 페이지 148 포함)를 빌드와 대조하여 전부 일치. 기존 Cloudflare beacon 삽입/email_off 주석 제거만 비교 정규화. 색인 최종 결과는 후속 기록으로 확정.
- 폐기 서비스의 활성 유지보수/Google sitemap 대상만 제외. 기존 D1 행·인증·통계·페이지 데이터는 보존. 폐기 GitHub Pages의 자동 push 배포 중지, YAML 구문 수정. 활성 도구 검사는 유지.
- 블로그 URL Inspection은 기존 수동 실행 또는 [blog-index-audit] 커밋으로 실행. 일반 setup 이벤트가 명시적 검사 실행을 취소하지 않도록 대기열을 분리. 실패/미확인 색인은 성공으로 표시하지 않음.

- Google 읽기 함수 v21이 HTTP 546 및 WallClockTime 종료. URL Inspection 후 불필요한 전체 검색·수익 보고서를 기다리는 경로를 분리하여 기존 함수 v22로 배포. 기존 인증 검증·기본 보고서 경로는 보존; 인증/기본보고서/오류응답 회귀 검사 통과. 실조회 결과 확인 전 색인 성공으로 표시하지 않음.

# 최신 작업 — 2026-11-21 아브레다 도메인 통합

**일반 ChatGPT Plus 인수인계:** [최종 작업 보고서](DOMAIN-INTEGRATION-2026-11-21.md), [앱별 주소/검수 CSV](../site-factory/ops/domain-audit-20261121/inventory.csv), [검증 원천 폴더](../site-factory/ops/domain-audit-20261121/).

- 기존 공개 앱 71개 중 70개 아브레다 대표 주소, 하루한칸 1개 이전 보류. 이번에 39개 통합, Supabase 주소 39행 갱신. 공용 등록 67행과 앱 전체 수는 다름.
- 한·영 블로그 각 34글. 기존 주소는 기능 유지 및 canonical 적용. 디자인/기능/기록 삭제 없음.
- 통합/운영 검사 [44882826087](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/44882826087) completed/success. 최종 정책·블로그 [44883268672](https://github.com/ghfmf1-coder/my-daily-life/actions/runs/44883268672) completed/success.
- Supabase 공개 수집기 v5 배포, 새 origin 39개 진단 통과, 자동화 표시 실데이터 기록 확인. GA4 page_view/tool_complete 204 확인. 최근 GA4 빈 보고서 원인은 미확정.
- 추가 미등록 proto-lab 배포 발견. 소스/방문자 미확인이므로 보류. 통합 불가능으로 확정한 앱 없음, 폐기 없음.
- 남음: DNS secret 부재로 하루한칸 연결, AdSense 로그인/Ready·광고 준비, 관제센터 Worker/D1 최신 표시, 전체 색인/CWV·콘텐츠 심사. 완료로 오인하지 말 것.
- 실제 변경·통계 지표 정의·권한 제한·실패 이력은 최종 보고서 참조. 아래 과거 기록은 당시 이력으로 보존.

# 현재 운영 상태 — 작은도구함

## 최신 전체 검수 — 2026-11-10 (한국 시간)

- 일반 ChatGPT Plus 인수인계 원문: [웹앱별 검수표와 장애 근거](FLEET-AUDIT-2026-11-10.md), 기계 판독 원천: [fleet-audit-20261110.json](../site-factory/ops/fleet-audit-20261110.json).
- 공개 웹앱 71개(도구 70 + 하루한칸), 허브 별도. 공개 72페이지 HTTP·필수 JS/CSS·canonical·사이트맵 정상. D1 원장 72행은 앱 71개와 기존 카드 별칭 1행이며 실제 앱 수와 혼동하지 않는다.
- 최신 feat/second-ten-tools-20261110의 검증된 변경은 main에 포함. 신규 10개 운영 배포·정상/오류 입력·다운로드 내용·모바일·저장 재표시 검증 성공. 기존 성공 검사 재사용, 근거가 없던 Work 29개는 운영 기능/CSV 검사 성공.
- 문제 유형 10건 중 8건 수정·운영 검증, 2건 남음: 마지막 인증이 401인 Worker 최신 UI, 카드 원장의 보존된 별칭 두 행 표시. 오래된 source 기록·통계·서비스 ID는 삭제하지 않았다.
- 수정/배포 d35bdf8f2253070bc13c25dea44505be24de629e; 운영 배포 Actions 42792279034 success; 유지보수 42793246913 success(44/44 및 브라우저 12/12); 신규 QA 42793246943 success; Work QA 42794267343 success.
- Supabase 신규 수집 대상 10행 등록, 카드 원천 URL 설정 1행만 대표 도메인으로 변경. raw event/daily 수치·분류·테이블 변경 없음. 신규 10개 및 카드 collector dryRun 202, QA 원천 이벤트 0.
- 실제 D1 카탈로그 자동 동기화 후 신규 10개 listed 확인(별도 cf_project=null). 원장/원천 감사 42793247308 및 42793306217 success. GA4·GSC 연결 정상이나 자료 없는 기간을 0으로 만들지 않는다.
- 네이버 실패는 카드 과거 별칭의 sitemap 대표 호스트 불일치(ValueError). e68b8765c6b588b76bf3152d29331a7747a7fb44로 확인된 같은 프로젝트의 대표 도메인만 제출. 42795084232 completed/success; 이전 별칭/접수는 canonical_alias로 별도 보존, 검색 색인은 unknown.
- 신규 10개는 deploy_mode=hub_only. 이후 직접 Pages 생성/새 DNS 추가 금지. abreda.com의 기존 toolbox-hub를 통해 배포한다.
- 이번 조사에서 Worker Secret 갱신 근거는 없었다. 마지막 settings_read 401/CF10000 및 token verify 401/CF1000을 동일 조건으로 재시도하지 않았으며, 관리자 Access 경계 확인을 최신 UI·통계 화면 성공으로 바꾸지 않았다.
- 이전 날짜의 검증 이력은 아래에 보존하며 현재 상태는 이 절과 위 검수표/최신 실제 Actions를 우선한다.


**최신 사용자 결정: 네이버 사이트별 수동 소유확인·보안문자 및 계정 사이트맵 수동 제출은 운영 범위에서 제외. 하단 최신 결정이 과거 대기 목록보다 우선합니다.**

과거 재검증: 2026-10-23, 실행 39886417033 및 39886419519 모두 completed/success. Google 색인·처리 건수 표는 00:57 감사 시점이며, 이후 인증·동기화 재검증과 네이버 결과는 하단 실행 증거를 따릅니다. 일반 ChatGPT Plus는 이 문서와 [CHATGPT-OPERATIONS.md](CHATGPT-OPERATIONS.md), [AGENTS.md](../AGENTS.md)를 먼저 읽고 최신 실행으로 갱신합니다. 과거 대화가 자동 공유된다고 가정하지 않습니다.

## 실제 운영 검증

| 항목 | 결과 |
|---|---|
| 운영 주소 | https://adminivo.com/next/ 유지 |
| 저장소 | ghfmf1-coder/my-daily-life 유지 |
| Cloudflare 인증 | 별도 D1 Read 토큰 활성·실제 SELECT 정상. 기존 Pages 토큰 권한 확대 없음 |
| 원장 | 운영 서비스 51개, 기존 21개 및 신규 30개 존재 |
| 누락·중복 | 신규 누락 없음, production 프로젝트 누락 없음, canonical URL·service ID 중복 각각 0 |
| 신규 30개 상태 | deployed_not_listed는 원장 등록됨·공개 디렉터리 미등재를 의미 |
| 자동 동기화 | CATALOG ok (00:54:55 UTC), GSC ok (00:00:58 UTC), 지연·오류 없음. ADSENSE no_rows는 자료 없음 |
| Google OAuth | 기존 연결 refresh·실제 sites API 정상. 관리·신규 소유권 capability 모두 true |
| Google 소유권 | 원장 URL 51개 모두 accessible. 서로 다른 사이트 루트 47개 모두 인증·속성 접근 확인 |
| Google 사이트맵 | 47개 모두 제출됨. 재실행 already_submitted 47·attention 0 |
| 사이트맵 처리 | 최종 조회에서 고유 47개, pending 41개·오류 0·경고 0. 제출과 처리 완료를 구분 |
| Google URL 검사 | 원장 URL 51개 중 PASS 36·NEUTRAL 15. 해당 URL의 색인 버전이며 전체 사이트 색인 보장 아님 |
| 검색 성과 | 조회 기간 2026-09-26~2026-10-20. API 반환 행: novel.abreda.com/en/, 2026-10-17, 노출 1·클릭 0. 다른 사이트의 자료 없음은 0 확정 아님 |
| 네이버 | 공개 47개 정상·IndexNow HTTP 200 수신 기록. 소유확인/계정 사이트맵 제출 9개, 미완료 38개는 사용자 결정으로 수동 처리 범위에서 제외 |
| 보존 | 감사는 D1 읽기만 수행. 기존 원장·통계·성과·OAuth 삭제/초기화 없음. 전체 과거 기록 전후 체크섬 검사는 미실시 |

## 실제 실행 증거

- Google 전체 설정 재검증 **success**: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39880905498
- 최종 D1·Google 읽기 감사 **success**: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39880963207
- 누락 사이트맵 수정 배포·기존 회귀 검사 **success**: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39880807833
- 재개 첫 실행 39880623650은 소유권 잔여 3개 성공·사이트맵 1개 누락으로 failure였고, 위 후속 실행에서 해결됨.
- 실제 중고차 사이트맵 파일을 추가하고 배포. 인증용 재배포도 factory.prepare를 사용하도록 고쳐 생성된 검색 파일을 보존.
- OIDC 보안 검사 통과: 정상 서명 허용, 잘못된 repo/owner/ref/workflow/event/audience/issuer/시간/알고리즘/변조 거부, audit/setup 신원 교차 사용 거부.

## Work 없이 운영

기존 Worker의 분당 원장 동기화와 Google 수집 Cron 유지. GitHub 읽기 감사와 Google setup은 각각 UTC 매 6시간 37분·47분 및 지정 배포 완료 후 실행합니다. GitHub 예약 실행은 지연될 수 있습니다.

Google setup은 현재 활성입니다. search-setup-request.json은 paused:false이며 워크플로 reconcile 활성·cancel-in-progress:false입니다. Plus의 GitHub 파일 쓰기로 requestId만 새 값으로 바꾸면 재실행됩니다. 실행 도구가 있는 채팅은 최신 main 작업 재실행도 가능합니다. 없는 경우 Actions UI를 사용하며 Work가 필수 조건은 아닙니다.

서버 v17은 paused가 정확히 false인 경우만 setup 쓰기를 허용하고, 제어 파일 조회 실패는 차단합니다. 중단 요청 시 paused:true로 바꿉니다. 이미 처리된 항목은 재사용하고 소유권·서비스를 삭제하지 않습니다.

## 남은 확인

1. 네이버 수동 소유확인·계정 사이트맵 제출은 사용자 결정으로 제외. 과거 대기 목록을 필수 미완료 작업으로 재개하지 않음. 자동 공개 수집 알림은 유지.
2. Google pending 사이트맵과 NEUTRAL URL은 후속 읽기 감사에서 확인. 색인을 강제로 완료 처리하지 않음.
3. 새 임시 사이트 생성 실험은 미실시. 기존 30개 실제 배포와 D1 일치 및 성공 production 프로젝트 동적 대조·배포 후 감사 경로를 확인했음.

## 유지할 소스와 인증

- Cloudflare Worker: site-factory/admin-worker/worker.mjs. Google edge 소스로 덮어쓰지 않음.
- Google: 기존 Supabase 프로젝트 ytifxhpizractdeytrok, 함수 toolbox-google-ads-oauth v17. 소스 site-factory/admin-worker/google-oauth-edge/.
- 읽기 감사: .github/workflows/work-registry-readonly-audit.yml
- 등록/제출: .github/workflows/toolbox-google-setup.yml
- 드라이버: site-factory/ops/google_search_setup.py
- 제어: site-factory/ops/search-setup-request.json
- GitHub Secret 이름만: CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_D1_READ_TOKEN, CLOUDFLARE_API_TOKEN. 실제 값은 기록하지 않음.
- Google refresh token·client secret은 기존 Supabase 비밀/암호화 저장에 유지. GitHub는 별도 audit/setup OIDC 사용.

Google 재동의와 기존 프로젝트 Site Verification API 활성화는 완료됐습니다. 실제 새로운 오류 근거 없이 반복 요청하지 않습니다. Cloudflare 원격 로그인 과거 실패를 계정 부재로 해석하지 않습니다.

변경 이력: [OPERATIONS-CHANGELOG.md](OPERATIONS-CHANGELOG.md). 최초 과거 검증: [OPS-VERIFICATION-2026-10-22.md](OPS-VERIFICATION-2026-10-22.md). 최신 실제 로그가 과거 기록보다 우선합니다.

## 네이버 공식 화면 후속 확인 — 2026-10-23

사용자가 추가 보안 확인을 완료한 뒤 공식 서치어드바이저 계정 목록·사이트별 요약을 확인했습니다. 계정 이름·비밀번호·쿠키는 기록하지 않습니다.

| 사이트 | 계정 등록 | 사이트맵 | 노출/클릭·진단 |
|---|---|---|---|
| https://abreda.com | 확인 | 등록됨 | 정보 없음 |
| https://csv.abreda.com | 확인 | 등록됨. 제출 목록 sitemap.xml, 26.10.18 21:08:10 | 정보 없음 |
| https://manuscript.abreda.com | 확인 | 등록됨 | 정보 없음 |
| https://novel.abreda.com | 확인 | 등록됨 | 정보 없음 |

각 요약에서 HTTPS 리다이렉션 정상, 보안 인증서는 '확인중 입니다.'로 표시됐습니다. 사이트맵 등록은 네이버 전체 색인 완료의 증거가 아닙니다. 제공되지 않은 노출·클릭을 0으로 표시하지 않습니다. 기존 4곳의 사이트맵은 중복 제출하지 않았습니다.

목록 근거: https://searchadvisor.naver.com/console/board

다음 43개 루트는 이 절의 최초 확인 시 계정 미등록이었으며, 이후 계정 항목 추가와 태그 배포를 완료했습니다. 현재는 소유확인 CAPTCHA 및 계정 사이트맵 제출 대기 목록입니다. Google 등록·IndexNow 수신과 구분합니다.

- https://my-daily-life.pages.dev/
- https://stl-print-check.abreda.com/
- https://tb-aquarium-water-lab.pages.dev/
- https://tb-audio-quality.pages.dev/
- https://tb-camera-lens-check.pages.dev/
- https://tb-card-grading-lab.pages.dev/
- https://tb-certificate-batch.pages.dev/
- https://tb-class-schedule-check.pages.dev/
- https://tb-comic-condition-lab.pages.dev/
- https://tb-detail-image-review.pages.dev/
- https://tb-dst-embroidery.pages.dev/
- https://tb-epub-preflight.pages.dev/
- https://tb-event-seating.pages.dev/
- https://tb-exam-variants.pages.dev/
- https://tb-gem-photo-inspection.pages.dev/
- https://tb-inventory-diff.pages.dev/
- https://tb-invoice-reconcile.pages.dev/
- https://tb-keyboard-switch-diagnostics.pages.dev/
- https://tb-lease-registry-diff.pages.dev/
- https://tb-move-evidence.pages.dev/
- https://tb-moving-boxes.pages.dev/
- https://tb-option-combinations.pages.dev/
- https://tb-pdf-preflight.pages.dev/
- https://tb-photo-contact-sheet.pages.dev/
- https://tb-photo-duplicates.pages.dev/
- https://tb-purchase-three-way.pages.dev/
- https://tb-question-similarity.pages.dev/
- https://tb-shipping-audit.pages.dev/
- https://tb-shotlist-maker.pages.dev/
- https://tb-show-cues.pages.dev/
- https://tb-silence-finder.pages.dev/
- https://tb-sneaker-condition-lab.pages.dev/
- https://tb-static-site-check.pages.dev/
- https://tb-subtitle-sync-studio.pages.dev/
- https://tb-survey-review.pages.dev/
- https://tb-svg-laser-check.pages.dev/
- https://tb-tournament-maker.pages.dev/
- https://tb-trip-supplies.pages.dev/
- https://tb-used-car-inspection.pages.dev/
- https://tb-video-delivery-check.pages.dev/
- https://tb-vinyl-condition-lab.pages.dev/
- https://tb-webtoon-preflight.pages.dev/
- https://watch-inspection-lab.abreda.com/

## 네이버 자동화 운영 검증 — 2026-10-23 01:22 UTC

- 계정 목록 실제 DOM: 47개 항목, 43개 소유확인 진행 표시. 로그인 재요청 없이 기존 세션으로 등록 항목을 추가.
- 공개 인증 태그 43개 운영 페이지 확인. 전체 47개 IndexNow 공개 파일·유효한 사이트맵·robots 사이트맵 안내 확인.
- 직접 네이버 IndexNow HTTP 200: 47개(이번 응답 또는 앞선 실제 수신 기록). 계정 소유확인·사이트맵 제출·실제 색인과 별개.
- 검증 실행 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39883449374
- 승인 사이트 기존 회귀 검사 및 배포 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39882895140
- 배포 후 Google setup success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39883412886
- 후속 D1/Google 감사 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39883239570 (원장 51·누락/중복 없음·동기화 정상·Google 접근 불가 없음).
- 초기 Naver 실행 39882737690은 단일 URL POST 422 및 잘못된 원장 대표 프로젝트 선택으로 실패. 공식 단일 URL GET 사용과 실제 Pages domain→project 매핑으로 수정 후 위 성공 확인. abreda.com은 원장 첫 대표값 tb-pages-csv-column-extractor와 실제 serving project tb-toolbox-hub가 달랐음. 원장 ID/데이터를 변경하지 않고 배포 대상만 API로 판별.
- 자동등록 방지 화면 실제 문구: '프로그램을 이용한 자동등록을 방지하기 위해 보안절차를 거치고 있습니다.' 현재 소유확인 CAPTCHA를 우회·해제하지 않았고, 소유확인 성공으로 보고하지 않음.

### Plus가 읽고 실행할 파일

- 최신 자동 결과: site-factory/ops/naver-search-result.json
- 공개 인증 태그 및 소유확인/계정 사이트맵 마지막 확인 상태: site-factory/ops/naver-public-sites.json
- Plus 재실행 요청: site-factory/ops/naver-search-request.json의 requestId를 새 값으로 저장.
- 워크플로: .github/workflows/toolbox-naver-search.yml. UTC 매 6시간 17분, Google setup 완료 후, 요청 파일 갱신 시 실행.
- 기존 Google setup은 UTC 매 6시간 47분 및 지정 배포 완료 후 D1의 새 사이트를 처리. 네이버 자동화도 실제 D1을 매번 읽어 새 사이트를 발견하고 공개 증명 파일/사이트맵 안내를 배포한 뒤 수집 요청.
- 승인 사이트의 일반 배포도 공식 네이버 IndexNow에 직접 통지. 변경 없는 결과는 재사용하고 새 URL/공개 콘텐츠 변경을 통지하도록 보완.
- 미래 사이트의 네이버 계정 소유확인 태그는 공식 화면에서 발급받기 전까지 생성했다고 가정하지 않음. 미등록/소유확인 대기는 명시적으로 보고. 현재 지원 경로에서 계정 CAPTCHA 단계를 GitHub-only 무인 처리했다고 주장하지 않음.
- 계정 등록 결과는 consoleStatus, 계정 사이트맵 제출은 sitemapSubmission, 공개 사이트맵 유효성은 sitemapFile, IndexNow 수신은 indexNow.http로 분리. publication=live가 계정 소유확인을 뜻하지 않음.

공식 근거: https://searchadvisor.naver.com/guide/indexnow-request , https://searchadvisor.naver.com/guide/indexnow-faq . IndexNow는 서치어드바이저 사이트맵 제출과 같지 않으며 수신 성공이 색인을 보장하지 않습니다.

이번 자동화에 네이버 비밀번호·쿠키·OAuth를 저장하지 않았으며 추가 유료 서비스를 도입하지 않았습니다. Work/브라우저가 종료돼도 공개 수집 요청 자동화와 결과 조회는 GitHub에서 유지됩니다. 네이버 계정의 무인 소유확인까지 완료됐다는 뜻은 아닙니다.

## 최신 계정 확인 및 한글 알림 — 2026-10-23 01:34 UTC

- 사용자가 이번 네이버 소유확인 보안문자 처리를 승인했습니다.
- my-daily-life.pages.dev는 계정 목록에서 소유확인 완료를 확인하고 sitemap.xml 제출 목록을 확인.
- stl-print-check.abreda.com 및 tb-aquarium-water-lab.pages.dev는 실제 '사이트 소유 확인이 완료되었습니다' 응답과 제출된 sitemap.xml 행을 확인.
- 기존 4개를 포함해 계정 소유확인·사이트맵 제출 7개 완료, 40개 대기.
- tb-audio-quality.pages.dev에서 승인된 보안문자 1회 제출 후 '자동등록을 방지하기 위한 보안절차 검증에 실패하였습니다' 응답. 이 브라우저에서 반복 시도를 중단했습니다. 계정 부재나 로그인 실패로 해석하지 않습니다.
- 실패한 보안문자 내용·답·계정 개인정보·쿠키는 저장하지 않습니다. 성공한 상태만 naver-public-sites.json에 반영.
- 사용자가 알림을 한글로 요청했습니다. 워크플로 12개 제목과 실행 제목, 단계명, 구글/네이버 요약, 유지보수 오류/복구 알림 본문을 한글로 변경. 기계용 상태 키·진단 코드·파일명과 보안 검증은 유지.
- 워크플로 이름을 참조하는 workflow_run 연결을 같은 커밋에서 함께 변경. OIDC의 워크플로 파일 경로·audience·권한은 유지.
- 일반 Plus의 GitHub 연결은 최신 결과 JSON을 읽고 재실행 요청 파일의 requestId를 변경하는 기존 경로를 사용. 브라우저 보안문자 처리와 서버 자동 수집은 구분합니다.

## 사용자 정정 반영 — ChatGPT 알림창 언어

사용자가 한글로 바꾸라고 요청한 대상은 ChatGPT 자체의 알림창이었습니다. GitHub 알림으로 잘못 해석해 바꾼 워크플로 제목·단계·요약과 본문은 원래대로 복구했습니다. 네이버 7개 실제 소유확인/사이트맵 제출 상태와 Plus용 실행·조회 기능은 유지합니다. 직접 작성하는 ChatGPT 작업 안내·질문은 한국어를 사용합니다. ChatGPT 앱의 고정 시스템 알림창을 이 저장소에서 바꿨다고 보고하지 않습니다.

오디오 도구는 승인된 보안문자 재확인에서도 검증 실패를 반환했습니다. 추가 반복 시도를 중단했으며 신규 소유확인 성공으로 표시하지 않습니다.

## 네이버 수동 소유확인 제외 — 2026-10-23 사용자 결정

사용자 지시로 사이트마다 네이버 계정 소유확인·보안문자를 처리하는 작업과 그에 종속된 계정 사이트맵 수동 제출을 기본 운영 범위에서 제외합니다. 이를 미해결 장애나 필수 후속 작업으로 취급하거나 자동으로 재개하지 않습니다. 사용자가 별도로 요청할 때만 진행합니다.

기존 등록·소유확인·제출 기록과 공개 인증 태그는 보존합니다. consoleStatus/sitemapStatus의 미완료 상태를 완료로 바꾸지 않습니다. 기존 Google 자동 소유확인·사이트맵 제출, D1 동기화, 네이버 공개 사이트맵·robots 안내·공식 IndexNow 수집 알림은 유지합니다. 네이버 계정 보고서가 없는 사이트의 노출·클릭은 확인 불가이며 0으로 표시하지 않습니다.

소유확인은 검색 노출의 필수 조건이 아닙니다. 검색과 무관하다는 뜻은 아니며, 등록/소유확인은 관리 보고서와 수집 관리에 쓰입니다. IndexNow 수신도 실제 색인·노출을 보장하지 않습니다. 공식 근거: 네이버 서치어드바이저 「사이트 등록 및 소유확인」 https://searchadvisor.naver.com/guide/faq-start-register (문서 발표 연도 미표기, 2026-10-23 확인).

최신 실제 추가 검증: tb-audio-quality.pages.dev 및 tb-camera-lens-check.pages.dev 소유확인과 sitemap.xml 제출을 확인해 커밋 96227359ff5b89417c2081217f07c052a05d137c에 저장했습니다. 이전 절의 대기/실패 기록은 당시 이력이며 최신 사이트별 상태는 naver-public-sites.json을 따릅니다. 다음 tb-card-grading-lab.pages.dev 보안문자 단계에서 수동 등록 작업을 중단했습니다.

## 최종 재점검 — 2026-10-23

- 감사의 누락된 실패 판정을 수정: service ID 중복, Google 속성 접근 누락, Google 사이트맵 query_failed이면 실행 실패. 이전 성공 로그도 다시 확인했으며 당시 실제 누락/중복은 없었음.
- 수정 후 운영 감사 completed/success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39886417033 . 실제 D1 51개, 누락 없음, canonical/service ID 중복 0, 동기화 지연/오류 없음. Google 51 URL accessible, 사이트맵 조회 모두 ok, URL 검사 PASS 36·NEUTRAL 15.
- 네이버 재검증 completed/success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39886419519 . 결과 checkedAt=2026-10-23T01:52:41.554934+00:00, 47개 live·HTTP 200 수신 기록, 기술 오류 없음. 계정 확인/제출 9개·미완료 38개는 제외 범위로 보존. 기존 HTTP 수신 기록 재사용과 새 요청을 구분함.
- GitHub OIDC 원본 보안 테스트를 다시 실행해 정상 서명 허용, 잘못된 issuer/audience/repo/owner/ref/workflow/event/time/algorithm·변조·키 누락 거부 및 setup/audit 교차 신원 거부 통과.
- 한계: D1 전체 과거 기록 체크섬 대조·새 임시 사이트 추가 실험은 하지 않음. Google/네이버 실제 전체 색인 완료 보장 없음. Cloudflare 토큰 만료 시각은 verify 응답에서 not_provided이므로 만료일을 확정하지 않음. 일반 Plus 자체의 도구 권한은 그 채팅에서 확인해야 함.

## 검색 콘텐츠 전량 개선·배포 — 2026-10-23

- 사용자 요청에 따라 구글 공식 Search Central의 Search Essentials·people-first·spam·다국어 URL 기준을 `docs/SEO-PUBLISHING-PRINCIPLES.md`에 고정하고 AGENTS.md에 필수 검수 규칙을 연결함.
- 신규 독립 도구 30개 `work-sites/*/public/index.html`에서 반복된 시험판·무관한 파일 설명을 도구별 실제 사용 방법·지원 한계로 교체하고 meta description을 고유 작업 목적에 맞춰 변경. CSV 저장 함수 누락이 있던 초기 독립 도구를 보완하고 결과 영역 접근성 정보를 추가함. 코드 커밋 1f0f5a449dafbab2932852985a48a855ca3fb791, 816ea0b981aebc83ac4b0a4e4f72b4f1912c2a31, 880890c5dac8052b8222690fb0c6cbec3b0d2515.
- 신규 배포/정적 구문 검사 **completed/success**: 20개 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39897242922 , 9개 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39897242966 , 배송 대조 1개 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39897194819 . CI 성공이 모든 사용자 입력·출력 정답 보장은 아님.
- 기존 한·영 공개 가이드 21개는 `site-factory/scripts/seo_guides.py`의 공통 렌더러에서 본문 `<main>` 안에 설명을 넣도록 변경. 유효하지 않은 회귀 테스트의 HTML 이스케이프 비교·배송 UI form 가정도 수정. 코드 커밋 64c652dfec532757239625feb250ad9ebee35757.
- 기존 승인 사이트 재검사·개별 Pages 배포 **completed/success**: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/39897545260 . 작업 24개(검사 1·배포 23)는 모두 성공. 내부 관리용 프로젝트도 행렬에 포함됨. 21개 사용자 공개 가이드와 23개 배포 작업 수를 동일 개념으로 오인하지 않음.
- 신규 문서 규범: docs/SEO-PUBLISHING-PRINCIPLES.md, 기록 커밋 1ecc7506fbc0769e43f20000765db243f058b28b.
- 최종 Google 색인·상단 노출은 별도 검증 대상. 마지막 확인된 URL 검사 PASS 36·NEUTRAL 15 및 47개 속성/사이트맵 상태는 기존 감사 지표로 보존; 콘텐츠 변경과 배포 자체로 PASS 증가나 트래픽 증가를 주장하지 않음. 당일의 독립 Search Console GSC Wizard 앱은 구독 만료로 사용 불가이지만 기존 GitHub/Google 공식 읽기 감사 자동화는 별도로 운영 중.
- 새 유료 서비스 사용 없음. D1 원장·OAuth·관제센터 URL·기존 통계 데이터는 변경하지 않음.

## 통계 복구 배포 진행 — 2026-10-23

잘못된 미연결과 신규 방문 누락을 수정. Supabase 함수는 배포됐고 Worker 배포는 기존 토큰 Workers API 403으로 차단됨. 공개 사이트와 원천 대조를 검증 중이며 전면 완료가 아님. 최신 근거·파일·차단 항목은 [STATISTICS-REPAIR-2026-10-23.md](STATISTICS-REPAIR-2026-10-23.md) 참고.

### 최신 통계 복구 검증 상태

51개 서비스 전체 운영 HTML·비콘·기존 영어 URL·무기록 진단 통과. D1/Google/Supabase 실제 원천 대조 성공 실행 39912767608. Google 51개 속성 접근 및 사이트맵 조회 정상, AdSense no_rows. 신규 30개 실제 배포 성공. 수정 코드·테스트·사이트별 결과는 저장소 보존. 관제센터 Worker 배포는 기존 Pages 토큰 Workers API 403 및 전용 배포 Secret 부재로 차단되어 UI/모바일 최종 검증 미완료. 이 차단이 해소되기 전 전체 완료라고 보고하지 않습니다.


## SEO·GA4 설치 경로 점검 — 2026-11-08

- Cloudflare 대시보드 로그인 재시도 중단. 기존 GitHub Actions Pages 배포와 기존 Secret을 사용하며 새 플러그인·유료 서비스·인증 토큰을 만들지 않음.
- 허브 한국어/영어 첫 제목을 실제 도구 기능으로 구체화하고 WebSite JSON-LD 및 Open Graph 제목·설명·언어·URL을 추가. 허위 평점·검색 실적·사이트 검색 URL을 만들지 않음.
- abreda.com으로 옮긴 다섯 도구의 언어 전환 링크가 /ko/ 또는 /en/ 홈페이지로 향하던 빌드 오류 수정. 각 도구의 한국어/영어 URL로 연결하며 canonical·hreflang·sitemap은 보존.
- factory는 site.json의 ga4_measurement_id에 실제 G- 측정 ID가 있을 때 공개 페이지에만 Google 태그를 삽입. 숫자형 속성 ID 거부, 기존 태그 중복 설치 거부, 관리자·noindex 페이지 제외. 기존 Supabase 비콘 보존.
- Windsor.ai에서 작은도구함 속성 563183346 연결 확인. 최근 7일·30일 hostname/sessions/screen_page_views 보고서는 빈 data를 반환. 이를 방문자 0이나 설치 성공으로 해석하지 않음.
- 원천 측정 ID는 현재 확보되지 않았으며 어느 사이트에도 테스트 측정 ID를 저장하지 않음. GA4 실제 설치·수집 검증은 미완료. 실제 ID를 확보하면 해당 사이트 설정만 변경해 기존 Actions로 설치할 수 있음.
- Supabase에는 기존 Google OAuth 연결 테이블이 있으나 측정 ID 설정 컬럼은 확인되지 않음. 암호화 OAuth/비밀값은 읽거나 출력하지 않았고 DB 변경 없음.
- 기존 감사 실행 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42435810149 에서 D1 원장·Google 조회는 통과, csv.abreda.com의 기존 비콘 COLLECTOR_ENDPOINT_MISMATCH로 방문 원천 감사는 실패. 원천 대조/UI 전체 정상으로 보고하지 않음.
- 로컬 공장 회귀·GA4 제외/검증 테스트 56개 및 CSV·자막 JS 회귀 통과. 이 기록은 수정 코드 검증이며 운영 배포/수집 검증 완료와 구분함.
- 실행 환경의 공개 abreda.com HTTP 조회는 403을 반환. 운영 검증은 Actions 실행 결과를 사용하며 로그인 차단 원인으로 단정하지 않음.
- 관제센터 Worker 재배포는 별도 CLOUDFLARE_WORKER_DEPLOY_TOKEN 부재로 과거 차단됐음. 이 작업에서 Worker 코드·권한을 변경하지 않음.

### GA4 실제 측정 ID 확인 후 대표 배포 준비

- 기존 Google 로그인에서 작은도구함 웹 스트림 https://abreda.com (16295579102), 실제 측정 ID G-YHSK49NC2E를 확인. 계정/스트림을 새로 만들지 않음.
- 대표 허브 설정에 측정 ID 적용. Google 태그는 명시적 방문 통계 허용 후에만 로드. 거부/미선택/알려진 자동화/QA 요청은 Google 수집 없음. 쿼리·해시·입력값을 보내지 않으며 광고 신호를 비활성화.
- 개인정보 안내 한국어/영어에 선택적 GA4·쿠키·국외 처리·동의 변경을 반영. 실제 수신은 배포 후 별도 검증.

### SEO·관제센터 후속 수정 — 2026-11-08

- 앞선 SEO·언어 전환 수정 커밋 8de27bad5657afaa8bfb0ffebadb38fdee62952a의 기존 Pages 배포 작업들은 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42442051330 .
- 대표 GA4 동의 로더 준비 커밋 2d8d3ba54fefb005a1ca05c9e97c503f75aaa447. 이후 속성의 향상된 측정 변경이 자동 승인 검토에서 거부됨. 속성 전체 수집 설정 변경에 대한 별도 승인이 필요하다는 사유. 계정 설정은 변경하지 않음.
- ga4_collection_enabled=false로 실제 Google 수집을 비활성화. 실제 측정 ID와 동의·정보 제한 코드만 보존하며, 수집 승인·수신 검증 전에 전체 사이트로 활성 확장하지 않음. 코드 준비·태그 설치·실제 수신은 별개 상태.
- 기존 다섯 abreda.com 내부 도구와 pages.dev/ko/ 별칭은 한국어/영어 각각의 abreda.com 대표 canonical로 통일. 기존 주소·기능은 유지하고 legacy robots는 대표 사이트맵을 안내. 중복 한국어 별칭은 사이트맵에서 대표 URL로 중복 제거.
- 기존 네 곳의 공개 비콘 태그가 등록되지 않은 public collector ID로 추가돼 CSV 감사가 실패한 것을 확인. 원래 등록된 legacy collector·역사적 ID는 유지하고 잘못 추가된 public 태그만 빌드에서 제외. 내부 도구 페이지에는 해당 도구의 public 수집기만 사용해 허브 이중 집계 방지.
- 관제센터 소스에 기준일/7일/30일 분류 세션·페이지뷰·봇/자동화 제외 수·마지막 기록 시각 추가. likely_human은 사람 추정이며 고유 방문자로 표시하지 않음. 실제 기록 없는 일자·종류는 null. 새 공개 원천을 같은 날짜의 기존 분류보다 우선, 중복 snapshot은 최신만 반영. 과거 전체/수동 기록은 별도 보존.
- 도구 완료 및 GA4 비교 값은 실제 원천 행이 없으므로 수집 전/수신 대기로 표시. 서버에 Windsor 비밀키나 Google 토큰을 복제하지 않음. 원천 숫자를 만들어 넣지 않음.
- 기존 Supabase toolbox-admin-legacy-read v3 ACTIVE 배포. date+days=1/7/30 읽기만 확장하고 기존 Access/OIDC 인증 유지, DB DDL/DML 없음.
- 관제센터 Worker 배포는 기존 전용 Secret의 실제 유무를 Actions에서 확인. 없다면 그 단계만 중단하며 Pages 토큰 권한을 확장하지 않음.

### 사용자 정정 및 GA4 활성화 — 2026-11-08

- 사용자가 향상된 측정을 끄지 말라고 명시. 기존 스크롤·클릭·폼 자동 측정 설정은 변경하지 않고 유지한다. 앞선 전체 비활성화 방침은 철회.
- 기존 GA4 속성에 Toolbox developer tests 개발자 트래픽 제외 필터를 생성해 활성 상태 확인. debug_mode/debug_event가 있는 QA 이벤트만 일반 처리에서 제외하며 과거 데이터는 변경하지 않음. 기존 Internal Traffic 테스트 필터는 그대로 유지.
- 허브 ga4_collection_enabled=true. 일반 방문은 명시적 통계 허용 후 수집하며 쿼리/해시가 있는 일반 URL에서는 자동 이벤트가 입력 정보를 읽지 않도록 로드하지 않음. tb_debug=1은 오직 debug_mode 이벤트 검증 경로이며 Supabase 비콘은 기록하지 않음.
- 대표 내부 다섯 도구의 실제 처리 성공 분기에만 데이터 없는 toolbox:complete 이벤트 연결. 폼 제출 자체를 도구 성공으로 세지 않음.
- SEO·수집기 수정 배포 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42443027846 . 후속 원장/Google/방문 원천 감사 success: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42443357877 .
- 관제센터 최신 배포는 인증 테스트 통과 후 WORKER_API_HTTP_401로 실패: https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42443027815 . 전용 Worker 배포 Secret이 존재하더라도 API 인증이 유효하지 않아 현 운영 UI 반영은 미완료. Pages 배포 및 Supabase 읽기에는 영향 없음.

### 대표 실제 수신 및 공개 도구 확장

- GA4 DebugView에서 abreda.com 홈과 JSONL 도구의 page_view 실제 수신 확인. 디버그 전용 요청으로 Supabase 비콘에는 쓰지 않았으며 활성 개발자 필터가 일반 GA4 처리에서 제외. 실제 사람 방문 실적으로 보고하지 않음.
- 대표 JSONL 처리 UI 정상 결과와 단일 GA4 로더/단일 Google 스크립트, 새 대표 canonical 확인. 기존 pages.dev 주소도 실제 처리 정상이며 canonical/hreflang이 abreda.com을 가리킴.
- 나머지 승인된 공개 공장 도구·기존 30개 독립 도구·하루한칸 공개 소개 페이지에 동일 동의 태그 확장. 관리자와 로그인 후 기록 화면에는 삽입하지 않음. 개인 정보는 공통 안내로 연결.
- 독립 도구의 확인 가능한 성공 분기에만 데이터 없는 완료 이벤트 추가. 원고/파일/입력값을 이벤트에 넣지 않음.
- GA4의 enhanced measurement는 사용자 지시대로 유지. 일반 URL에 쿼리/해시가 있으면 자동 측정 로더를 실행하지 않는 제한이 있어 캠페인/검색/앵커 링크 방문이 GA4에서 누락될 수 있음. 기존 Supabase 집계와 합산하지 않음.
- 관제센터 API의 GA4 자동 비교는 서버 측 Analytics 조회 연결이 없으므로 아직 제공하지 않음. Windsor.ai 연결은 읽기 확인에 재사용했으며 임의 토큰 복제나 과거 자료 생성 없음.

### 최종 배포 확인 — 2026-11-08

- 공개 도구 GA4 확장 커밋: 7cf0486327d40d7cb4044916a88072fab813b151. 기존 공장 배포 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42445934869 , 20개 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42445934876 , 9개 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42445934893 , 배송 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42445934881 , GitHub Pages https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42445934862 모두 최종 success 확인.
- 대표 실제 운영 페이지에서 동의 UI·태그 중복 없음·JSONL 정상 처리·대표 canonical 및 언어 링크 확인. Google DebugView에 page_view 실제 도착 확인. 테스트는 debug_mode 및 활성 개발자 제외 필터를 사용하며 Supabase 수집기에서 제외.
- tool_complete 성공 분기 코드는 배포됐으나 이번 DebugView에서 실제 수신은 확인되지 않음. 완료 이벤트 수·전환율을 성공/0으로 보고하지 않음.
- Windsor Search Console sc-domain:abreda.com의 최근 30일 페이지별 원천 행 조회 정상. 검색 증가나 전체 색인 완료를 주장하지 않음.
- 관제센터 오늘/7일/30일 코드는 af5fa5793ef6e88997d6edb0c3a3f37c23baefa4에 저장됐고 인증/회귀 검사를 통과했으나 Worker API HTTP 401로 배포 차단. 유효한 전용 CLOUDFLARE_WORKER_DEPLOY_TOKEN 교체 전 운영 UI·모바일 검증은 미완료. Pages 토큰 권한을 확장하지 않았음.
- 네이버 자동 공개 알림의 일부 최신 요청은 IndexNow HTTP 403/non_json_error. 공개 sitemap/robots는 정상이고 기존 계정 인증 이력은 보존. 신규 수신/색인 성공으로 바꾸지 않으며 수동 CAPTCHA 작업은 제외 범위를 유지.
- GA4 서버 자동 조회·관제센터 비교 연결은 미완료. 기존 Supabase 분류 통계와 GA4 값을 합산하지 않음. DB 기록 삭제/초기화, 유료 서비스, 신규 사이트/서버 생성 없음.


## 최종 네 결함 재현·수정 — 2026-11-08

- 범위: Worker 인증 401, 유지보수 canonical/sitemap/hreflang 기대값, GA4 쿼리/앵커 누락, 실제 이벤트 수신·원천 대조만 재검수.
- check_sites.py는 조회할 기존 별칭 origin과 대표 URL을 분리. 이전된 다섯 도구의 ko/en 대표 주소만 abreda.com으로 비교하며 다른 사이트는 기존 자기 주소 유지. 실제 빌드 결과로 전체 검사를 재현했고 잘못된 옛 canonical은 여전히 실패함.
- GA4는 쿼리/해시 존재로 초기화를 중단하지 않음. Google 전역 설정과 명시적 page_view/tool_complete의 page_location/page_referrer는 쿼리·해시 없는 URL만 사용. 동의·거부·DNT/GPC·봇/QA 제외와 단일 초기화 유지.
- 완료 이벤트는 window capture에서 앱의 non-bubbling document 이벤트를 수신하도록 수정. debug URL에서만 준비/대기/SDK callback 상태를 DOM 속성으로 확인할 수 있고 사용자 입력이나 파일 값은 넣지 않음. 실제 Google 수신은 배포 후 별도 판정.
- Worker 배포는 자격증명 형식 및 실패 단계를 구분하고, 401/403일 때 사용자/계정 토큰 검증 API를 제한적으로 조회. 상태 및 숫자 오류 코드만 출력하고 token/ID/공급자 원문 메시지를 출력하지 않음. 인증이 실패하면 업로드하지 않음. 기존 권한·키·바인딩·라우트 변경 없음.
- 관련 모니터 재현 검사·GA4 동의/정상 쿼리/앵커 검사·Worker 인증/비밀값 미출력 검사를 통과. 실제 CI·배포·수신 결과는 후속 로그로 기록.

### 실제 GA4 재현 검사 경로

- 작업 브라우저의 정적 분석 스크립트 직접 열기는 ERR_BLOCKED_BY_CLIENT여서 그 브라우저 결과만으로 전송 성공을 판정하지 않음.
- 기존 유지보수 Chromium 검사에 디버그 전용 실제 수집 응답 검사를 추가. 한 도구의 성공 처리만 실행하고 Google collect의 이벤트명·정제 URL·debug 여부·응답 코드만 검사. client ID·쿠키·전체 요청·입력값은 출력하지 않음. 기존 Supabase 비콘은 QA/자동화 제외 유지.
- 이 검사는 일정 실행에서는 생략하고 이번 변경/배포/수동 실행에서만 수행. 실패하면 기존 유지보수 최종 판정도 실패하며 오류를 덮지 않음.


### 최종 운영 검증 결과 — 2026-11-08 05:56 UTC

- 코드: 270de3137bcde78939f06f93e8fb1b9b3c293b9a(별칭/대표 URL 모니터·GA4 정상 쿼리·Worker 안전 진단), ab935d68f21e3359f57decbab4e32fea16c7567e(실제 수집 검사), bb18ee16ac44b986652b05467be339660537984b(자동 초기화 이전 전역 기본값), 3a54a0cc0ec78ff7348e8cee827702987899a699(미사용 검색 매개변수 정규화). 회귀 보완 e02b155e26dd2a5e4cb2ef74e3a140ef30e20356 / e3e73955c76b9447d87e24a325c2999ef9f64fab.
- 최종 기존 공장 배포 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42452345037 의 checks와 모든 deploy 작업 success 확인. GitHub Pages 42452344983 성공. Pages 관리자 배포 성공은 별도 Worker 배포 성공을 의미하지 않음.
- 최종 유지보수 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42452607807 success. 실제 HTTPS/SEO 24 passed, 0 warnings, 0 failed. 데스크톱/모바일/실수집 검사 12 passed, 0 failed.
- 운영 JSONL 도구의 동의 후 정상 기능 성공을 실행. Google collect 응답에서 page_view와 tool_complete 각 하나, 각 HTTP 204, debug=true, sensitiveLeak=false. page_location은 https://abreda.com/tools/jsonl-validator/ 이고 쿼리/해시/참조자 쿼리 없음. 중복 태그/페이지뷰 검사 통과. DebugView 보고서 표시는 별도이며 수집 서버 204만으로 보고서 처리 완료를 단정하지 않음.
- 초기 실수집 재현에서 향상된 측정의 자동 page_view 중복 및 view_search_results의 합성 QA_SEARCH/debug 누락 발견. 전역 send_page_view=false를 consent보다 먼저 설정하여 중복 해결. 현재 정적 도구에서 사용하지 않는 q/s/search/query/keyword만 동의 후 SDK 로드 전에 history.replaceState로 제거. 경로·앵커·다른 매개변수·기존 history.state 유지. 스크롤/클릭/폼 포함 GA4 향상된 측정 설정은 끄지 않음.
- 이전 재현 시각 05:41:55 / 05:44:58 / 05:49:08 UTC의 일부 자동 이벤트는 debug=false였음. 합성 QA 검색어만 사용했으며 운영 통계에서 전부 제외됐다고 보장하지 않음. 과거 원천은 삭제하지 않음. 최종 05:56:10 UTC 검사는 두 이벤트 모두 debug=true이며 기존 활성 개발자 제외 필터 대상. GA4와 Supabase는 합산하지 않음.
- Worker https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42451104534 는 테스트 통과 후 settings_read HTTP 401, CF 10000으로 실패. user/account token verify 모두 HTTP 401 / CF 1000 / status unknown. 인증 거부는 확인됐으나 만료·폐기·IP 조건 중 어떤 원인인지 현 인증으로 구분 불가. 업로드/권한 확대/새 토큰 생성/바인딩 변경 안 함.
- 사용자 조치: 기존 Worker 전용 토큰의 활성 상태·IP 제한을 확인하고 GitHub Secret CLOUDFLARE_WORKER_DEPLOY_TOKEN을 유효한 원문 값으로 갱신. 토큰을 채팅에 붙이지 말 것. 이후 기존 Worker 워크플로 재실행 필요.
- Worker 미배포이므로 adminivo.com/next/의 새 오늘/7일/30일 UI 및 최신 UI와 원천 DB 일치 검증은 미완료. 소스 DB 점검 성공을 운영 화면 성공으로 대체하지 않음.


## 남은 장애 원천 재검증 — 2026-11-08 (한국 시간)

### 이번 변경과 배포

- GitHub 코드: https://github.com/ghfmf1-coder/my-daily-life/commit/04b95a8120f1e595af372262467240ed872215ad .
- public-visit-edge 및 legacy-visit-edge의 브라우저 UA/sec-fetch-mode만으로 likely_human을 부여하던 분류를 unknown으로 변경. 알려진 bot/automated는 그대로 분리. 실제 사람을 증명할 새 근거·쿠키·지문·IP 저장은 추가하지 않음. 정상 브라우저도 인간 여부가 미확인이므로 unknown 기록이 됨.
- public-visit-edge는 기존 record_toolbox_public_visit RPC의 false(이미 존재하는 event_id)를 accepted:false/duplicate:true로 정확히 응답. DB 함수·키·테이블·과거 이벤트·집계값 변경 없음.
- 운영 Supabase toolbox-public-visit v3, toolbox-visit-collector v8 ACTIVE 배포. 각 운영 URL에 dryRun:true를 사용한 HTTP 202 응답으로 Mozilla 브라우저 unknown, Playwright automated, Googlebot bot 확인. 모두 accepted:false/diagnostic:true. 테스트 ID 00000000-0000-4000-8000-000000000009의 public 이벤트 DB 행 0 확인.
- 기존 관제센터 모델에 unknownSessions/unknownPageviews를 추가하고 기존 likely_human과 별도 표시. historical likely_human의 원래 분류·수치를 재작성하지 않고 '기존 브라우저 추정·미확인'으로 안내. 둘 다 실제 사람이나 순방문자라고 단정하지 않음. worker.mjs에 같은 모델/JS 반영. Worker 배포 전이므로 이 UI는 운영 미검증.
- 관련 테스트: test-public-visit.cjs(정확한 origin/site ID, 무기록 분류, 중복 RPC 결과), test-performance.mjs(1/7/30일·중복 스냅샷·과거 보존·unknown 별도), 기존 test_visit_session.js(같은 탭/일의 첫 방문만 세션 표시·QA 제외), Worker 문법·임베드된 dashboard JS 일치·git diff --check 통과.
- 커밋의 [skip ci]는 갱신 근거 없는 동일 Worker 401 재시도와 무관한 전체 배포를 피하기 위한 것. 정상 SEO/사이트 배포/유지보수 검사는 반복하지 않음. Edge 배포는 위 기존 Supabase 함수에 직접 적용.

### 이상 방문 원천 (조회만 수행)

- public.toolbox_public_visit_events: tb-camera-lens-check, visit_day=2026-11-08, likely_human 396행 / is_visit=true 396행 / 서로 다른 event_id 396개. public.toolbox_public_visit_daily의 visits=396/pageviews=396과 일치.
- 한국 시간 15시 원천 358행, 08시 2행, 16시 36행. 15시 구간 일부 인접 요청은 같은 received_at으로 기록됐으나 동일 브라우저 또는 봇이라는 증거는 아님.
- event_id PK + INSERT ON CONFLICT DO NOTHING으로 동일 ID 재전송 중복은 방지됨. 매 요청 새 ID/isVisit:true를 보내는 동일 브라우저·테스트를 소급 연결할 정보는 없음. UA·IP·세션 ID·referrer는 테이블에 저장되지 않음.
- 검증된 결함은 헤더 휴리스틱으로 사람 추정을 부여하고 클라이언트 isVisit을 신뢰하는 구조. 396건의 실제 발생 주체가 사람/자동화/자체 테스트 중 무엇인지는 원천 데이터 부재로 검증 불가. 과거 이벤트를 삭제·재분류하거나 실제 방문자 수를 산출하지 않음.
- 수집기 교체 후에도 기존 카메라 likely_human 396행과 일별 396/396 유지 확인. 관제센터 최신 1/7/30일 화면과 DB 대조는 Worker 차단으로 미완료.

### Worker 인증 차단 (이전 실패 재시도 안 함)

- 워크플로 .github/workflows/toolbox-admin-worker.yml은 CLOUDFLARE_ACCOUNT_ID와 CLOUDFLARE_WORKER_DEPLOY_TOKEN을 그대로 참조. 배포기 Authorization: Bearer 원문 토큰 사용·형식 검사 후 설정 읽기 단계에서 실패. Secret 원문/변경 시각을 현재 연결로 조회할 권한은 없으며, 갱신됐다는 사용자 확인도 없어 동일 실패를 재실행하지 않음.
- 증거 https://github.com/ghfmf1-coder/my-daily-life/actions/runs/42451104534 , job 128640315477:
  - GET /client/v4/accounts/{account_id}/workers/scripts/tb-toolbox-admin-rebuild/settings => HTTP 401, cf_codes=10000, stage=settings_read.
  - GET /client/v4/user/tokens/verify 및 /client/v4/accounts/{account_id}/tokens/verify => 모두 HTTP 401, cf_codes=1000, status=unknown.
- 확인: API 인증 거부. 미확인: 토큰 만료/폐기/잘못된 값/IP 조건/정책 범위 중 정확한 하위 원인. 잘못된 계정 범위·권한 부족으로 단정할 근거 없음. 토큰 검증 자체가 실패하여 자동 복구/성공 배포 불가.
- 필요한 배포 권한: 대상 계정의 Account > Workers Scripts > Edit (API 이름 Workers Scripts Write). 현재 코드만 교체하는 PUT .../content용. Pages 토큰/D1/DNS/Routes 권한을 확대하지 않음.
- 사용자 경로:
  1. https://dash.cloudflare.com/profile/api-tokens → 기존 Worker 전용 토큰 → Edit/상세 → 활성 여부·시작/종료일·Client IP Address Filtering·Account Resources의 대상 계정·Workers Scripts Edit 확인. 계정 소유 토큰이면 계정 선택 → Manage Account → Account API Tokens에서 확인. 에이전트의 Cloudflare 브라우저 로그인은 재시도하지 않음.
  2. https://github.com/ghfmf1-coder/my-daily-life/settings/secrets/actions → Repository secrets → CLOUDFLARE_WORKER_DEPLOY_TOKEN 연필 → 유효한 기존 전용 토큰 원문만 입력 → Update secret. CLOUDFLARE_ACCOUNT_ID가 해당 계정인지 확인. 비밀값은 채팅/로그에 쓰지 않음.
  3. https://github.com/ghfmf1-coder/my-daily-life/actions/workflows/toolbox-admin-worker.yml → Run workflow → main → Run workflow.
- 재개 조건: 유효한 토큰/대상 계정의 검증과 settings 읽기 성공. 이후 Worker 업로드·bindings 보존·adminivo.com/next/ 운영 오늘/7일/30일 화면 및 원천 DB 대조 필요.

### GA4 보고서 실제 조회

- Windsor 계정 563183346 연결 정상. 2026-11-01~11-08 조회 status=done, 2026-11-08 abreda.com의 page_view event_count=3, tool_complete=3 반환. 기존 HTTP 204 코드 전송 검증에 더해 이제 보고서 행을 실제로 확인.
- 11-08 세부 조회: /tools/jsonl-validator/ tool_complete=3/page_view=2, / page_view=1. session_source_medium=(direct)/(none), test_data_filter_name=(not set). 커넥터 data_fetched_at=2026-11-08T10:34:48 UTC. 이 값을 실제 사람/전환율로 해석하지 않음.
- 현재 커넥터 결과는 비어 있지 않음. 과거 빈 응답이 수집 전/처리 지연/커넥터 동기화 중 어느 원인이었는지 당시 원천 처리 로그가 없어 판별 불가. 기존 테스트와 정상 이용을 구분할 debug 원천 항목이 이번 커넥터 행에 없어 과거 이벤트의 완전한 테스트 분리는 원천 데이터 부재로 검증 불가.
- 기존 동의·GA4 코드·개발자 제외 설정은 변경하지 않음. 테스트를 운영 보고서에 넣기 위한 정상 방문 생성도 하지 않음. Supabase와 GA4는 절대 합산하지 않음. GA4 보고서 수신은 확인, 과거 트래픽의 실제 이용자 구분은 부분 완료.

### 기존 자동 운영

- 최신 읽기 감사 42460023887, Google setup 42460001537, 네이버 공개 알림 42460023811 모두 completed/success 확인. 이전 네이버 실패는 후속 성공과 구분.
- site-factory/ops/naver-search-result.json checkedAt=2026-11-08T07:45:07.572392+00:00, 현재 항목의 IndexNow는 이전 접수(previous_receipt)를 보존하며 indexing=unknown. 접수 이력/워크플로 성공을 실제 검색 색인으로 바꾸지 않음.
- 기존 SEO/유지보수 성공 42452607807과 사이트 배포 42452345037 유지. 이번에 불필요한 재실행 없음.
