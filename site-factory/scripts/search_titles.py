"""Canonical human-readable capability names. No claim of measured search volume."""
import re
from html import escape
TITLES = {
  "appliance-energy-calculator": [
    "가전제품 전기 사용량 계산기",
    "Appliance Electricity Usage Calculator"
  ],
  "aquarium-water-lab": [
    "수족관 수질 검사 기록·분석",
    "Aquarium Water Test Analyzer"
  ],
  "base64-text-codec": [
    "Base64 인코딩·디코딩",
    "Base64 Encoder and Decoder"
  ],
  "bulk-file-renamer": [
    "파일명 일괄 변경기",
    "Bulk File Renamer"
  ],
  "business-days-calculator": [
    "영업일·근무일 계산기",
    "Business Days Calculator"
  ],
  "camera-lens-check": [
    "중고 카메라 렌즈 점검",
    "Used Camera Lens Checklist"
  ],
  "card-grading-lab": [
    "포켓몬·트레이딩 카드 상태 및 센터링 검사",
    "Trading Card Condition and Centering Check"
  ],
  "color-contrast-audit": [
    "텍스트·배경 색상 대비 검사",
    "Text and Background Contrast Checker"
  ],
  "comic-condition-lab": [
    "중고 만화책 상태 점검",
    "Comic Book Condition Checklist"
  ],
  "csv-column-extractor": [
    "CSV 열 추출기",
    "CSV Column Extractor"
  ],
  "csv-empty-row-remover": [
    "CSV 빈 행 제거기",
    "CSV Empty Row Remover"
  ],
  "csv-merge-studio": [
    "CSV 파일 병합기",
    "CSV File Merger"
  ],
  "cut-plan-optimizer": [
    "자재 재단 배치 계산기",
    "Sheet Material Cutting Layout Calculator"
  ],
  "dimensional-weight-calculator": [
    "택배 부피무게 계산기",
    "Dimensional Weight Calculator"
  ],
  "discount-coupon-calculator": [
    "할인율·쿠폰 가격 비교 계산기",
    "Discount and Coupon Price Calculator"
  ],
  "document-scan-studio": [
    "문서 사진 원근 보정기",
    "Document Photo Perspective Corrector"
  ],
  "file-transfer-time-calculator": [
    "파일 전송시간 계산기",
    "File Transfer Time Calculator"
  ],
  "fuel-cost-calculator": [
    "자동차 주유비 계산기",
    "Fuel Cost Calculator"
  ],
  "gem-photo-inspection": [
    "보석 사진 상태 점검",
    "Gemstone Photo Inspection"
  ],
  "group-order-summary": [
    "단체 주문 취합·금액 계산기",
    "Group Order Organizer"
  ],
  "handover-checklist": [
    "중고 거래 인수인계 체크리스트",
    "Secondhand Handover Checklist"
  ],
  "image-compress-lab": [
    "사진 용량 줄이기·크기 조절·형식 변환",
    "Image Compressor, Resizer and Converter"
  ],
  "json-pretty-validator": [
    "JSON 포맷 정리·오류 검사",
    "JSON Formatter and Validator"
  ],
  "jsonl-validator": [
    "JSONL 파일 오류 검사기",
    "JSONL File Validator"
  ],
  "keyboard-switch-diagnostics": [
    "키보드 스위치 점검",
    "Keyboard Switch Diagnostics"
  ],
  "label-sheet-maker": [
    "A4 라벨 만들기",
    "Printable A4 Label Maker"
  ],
  "line-sort-deduplicate": [
    "텍스트 줄 정렬·중복 제거",
    "Text Line Sort and Deduplicate"
  ],
  "manuscript-lens": [
    "원고 반복 표현·긴 문장 검사",
    "Manuscript Repetition and Long Sentence Checker"
  ],
  "markdown-preview-lite": [
    "마크다운 미리보기",
    "Markdown Preview"
  ],
  "meal-timeline": [
    "요리 시간표 만들기",
    "Cooking Timeline Planner"
  ],
  "novel-planner": [
    "웹소설 회차·복선·등장인물 관리",
    "Novel Chapter and Character Planner"
  ],
  "pdf-compressor": [
    "스캔 PDF 용량 줄이기",
    "Scanned PDF Compressor"
  ],
  "pdf-page-workshop": [
    "PDF 병합·페이지 삭제·회전",
    "PDF Merge, Delete and Rotate Pages"
  ],
  "privacy-redactor": [
    "사진 개인정보 가리기",
    "Image Privacy Redaction Tool"
  ],
  "quote-document-maker": [
    "견적서 만들기",
    "Quotation Maker"
  ],
  "recipe-serving-calculator": [
    "레시피 인분 계산기",
    "Recipe Serving Calculator"
  ],
  "recurring-payment-finder": [
    "정기결제 내역 찾기",
    "Recurring Payment Finder"
  ],
  "room-layout-planner": [
    "방 평면도·가구 배치 만들기",
    "Room Layout and Furniture Planner"
  ],
  "secure-password-maker": [
    "비밀번호 생성기",
    "Password Generator"
  ],
  "seller-profit-math": [
    "판매 수수료·순이익 계산기",
    "Seller Fee and Profit Calculator"
  ],
  "share-qr-card": [
    "URL·와이파이 QR코드 만들기",
    "URL and Wi-Fi QR Code Generator"
  ],
  "shift-calendar": [
    "교대근무 달력 만들기",
    "Shift Work Calendar Generator"
  ],
  "sneaker-condition-lab": [
    "중고 운동화 상태 점검",
    "Sneaker Condition Checklist"
  ],
  "srt-sdh-cleaner": [
    "SRT 자막 효과음·화자 표시 제거",
    "SRT SDH Subtitle Cleaner"
  ],
  "stl-print-check": [
    "STL 3D 프린팅 파일 검사",
    "STL 3D Print File Checker"
  ],
  "submission-auditor": [
    "제출 파일 누락·용량 검사",
    "Submission File Checklist"
  ],
  "subtitle-sync-studio": [
    "자막 싱크 조정기",
    "Subtitle Sync Adjuster"
  ],
  "text-case-converter": [
    "영문 대소문자 변환기",
    "Text Case Converter"
  ],
  "text-diff-checker": [
    "텍스트 비교·차이 찾기",
    "Text Difference Checker"
  ],
  "text-to-columns-converter": [
    "텍스트 열 분리기",
    "Text to Columns Converter"
  ],
  "unit-price-calculator": [
    "단위가격 비교 계산기",
    "Unit Price Calculator"
  ],
  "unix-time-converter": [
    "유닉스 타임스탬프 변환기",
    "Unix Timestamp Converter"
  ],
  "url-component-codec": [
    "URL 인코딩·디코딩",
    "URL Encoder and Decoder"
  ],
  "used-car-inspection": [
    "중고차 점검 체크리스트",
    "Used Car Inspection Checklist"
  ],
  "vinyl-condition-lab": [
    "중고 LP 음반 상태 점검",
    "Vinyl Record Condition Checklist"
  ],
  "vtt-cleaner": [
    "VTT 자막 정리기",
    "VTT Subtitle Cleaner"
  ],
  "warranty-deadline-tracker": [
    "반품·보증기간 관리",
    "Return and Warranty Deadline Tracker"
  ],
  "watch-inspection-lab": [
    "중고 시계 상태 점검",
    "Watch Condition Checklist"
  ],
  "word-character-counter": [
    "글자수·단어수 세기",
    "Word and Character Counter"
  ],
  "worktime-analyzer": [
    "작업 단계별 시간 측정기",
    "Task Time Tracker"
  ],
  "audio-quality": [
    "오디오 파일 품질 검사",
    "Audio File Quality Checker"
  ],
  "certificate-batch": [
    "수료증 일괄 제작",
    "Batch Certificate Maker"
  ],
  "class-schedule-check": [
    "수업 시간표 충돌 검사",
    "Class Schedule Conflict Checker"
  ],
  "detail-image-review": [
    "상품 상세 이미지 검사",
    "Product Image Checker"
  ],
  "dst-embroidery": [
    "DST 자수 파일 검사",
    "DST Embroidery File Checker"
  ],
  "epub-preflight": [
    "EPUB 전자책 파일 검사",
    "EPUB File Checker"
  ],
  "event-seating": [
    "행사 좌석 배치",
    "Event Seating Planner"
  ],
  "exam-variants": [
    "시험 문제지 변형 만들기",
    "Exam Variant Maker"
  ],
  "inventory-diff": [
    "재고 수량 차이 비교",
    "Inventory Difference Checker"
  ],
  "invoice-reconcile": [
    "청구서·입금 내역 대조",
    "Invoice and Payment Reconciliation"
  ],
  "lease-registry-diff": [
    "부동산 등기부 변경사항 비교",
    "Property Registry Text Comparison"
  ],
  "move-evidence": [
    "입주·퇴거 사진 기록 정리",
    "Move-in and Move-out Photo Organizer"
  ],
  "moving-boxes": [
    "이사 박스 목록 관리",
    "Moving Box Inventory"
  ],
  "option-combinations": [
    "상품 옵션 조합 만들기",
    "Product Option Combination Generator"
  ],
  "pdf-preflight": [
    "PDF 파일 인쇄 전 검사",
    "PDF Preflight Checker"
  ],
  "photo-contact-sheet": [
    "사진 연락판 만들기",
    "Photo Contact Sheet Maker"
  ],
  "photo-duplicates": [
    "중복 사진 찾기",
    "Duplicate Photo Finder"
  ],
  "purchase-three-way": [
    "발주·납품·청구서 대조",
    "Purchase Order Three-way Match"
  ],
  "question-similarity": [
    "시험 문제 유사도 검사",
    "Question Similarity Checker"
  ],
  "shipping-audit": [
    "주문·송장 내역 대조",
    "Order and Tracking Audit"
  ],
  "shotlist-maker": [
    "촬영 목록 만들기",
    "Shot List Maker"
  ],
  "show-cues": [
    "공연 큐시트 만들기",
    "Show Cue Sheet Maker"
  ],
  "silence-finder": [
    "오디오 무음 구간 찾기",
    "Audio Silence Finder"
  ],
  "static-site-check": [
    "정적 웹사이트 파일 검사",
    "Static Website Checker"
  ],
  "survey-review": [
    "설문 응답 데이터 검사",
    "Survey Response Checker"
  ],
  "svg-laser-check": [
    "SVG 레이저 커팅 파일 검사",
    "SVG Laser Cutting File Checker"
  ],
  "tournament-maker": [
    "토너먼트 대진표 만들기",
    "Tournament Bracket Maker"
  ],
  "trip-supplies": [
    "여행 준비물 목록 만들기",
    "Travel Packing List Maker"
  ],
  "video-delivery-check": [
    "동영상 납품 파일 검사",
    "Video Delivery File Checker"
  ],
  "webtoon-preflight": [
    "웹툰 이미지 제출 규격 검사",
    "Webtoon Image Submission Checker"
  ]
}

def name(slug,lang,default=None):
    return TITLES[slug][0 if lang=='ko' else 1] if slug in TITLES else default

def patch_page(html,slug,lang,default=None):
    title=name(slug,lang,default)
    if not title:return html
    label=escape(title)
    full=label+' | ABREDA'
    html=re.sub(r'<title\b[^>]*>.*?</title>',lambda m:'<title>'+full+'</title>',html,count=1,flags=re.I|re.S)
    html=re.sub(r'(<h1\b[^>]*>).*?(</h1>)',lambda m:m[1]+label+m[2],html,count=1,flags=re.I|re.S)
    html=re.sub(r'(<meta\b[^>]*\bproperty=["\x27]og:title["\x27][^>]*\bcontent=["\x27])[^"\x27]*(["\x27])',lambda m:m[1]+full+m[2],html,flags=re.I)
    html=re.sub(r'(data-page-title=["\x27])[^"\x27]*(["\x27])',lambda m:m[1]+full+m[2],html)
    return html

def patch_hub(out):
    for slug in TITLES:
        for lang,prefix in (('ko','tools'),('en','en/tools')):
            p=out/prefix/slug/'index.html'
            if p.is_file():p.write_text(patch_page(p.read_text(encoding='utf-8'),slug,lang),encoding='utf-8')
