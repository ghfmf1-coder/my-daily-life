"""Final, hub-only presentation and behaviour for the public bilingual routes."""
import re
from html import escape, unescape
from pathlib import Path
from collections import Counter

HOST = 'https://abreda.com'
# Map a concrete next task, not just matching terms in the URL. Some bilingual
# pairs cover different subjects. Leave unrelated guides without a promotion.
TASKS = [
    ('image-compress-lab', '사진을 첨부하기 전에 용량을 줄여 보세요.', 'Reduce image size before attaching photos.',
     'gmail-large-attachment-drive-link jpg-png-webp-which-format convert-iphone-heic-photos-to-jpg-batch'),
    ('pdf-compressor', '스캔한 PDF가 크다면 사본을 압축하고 글자가 선명한지 확인하세요.', 'For a large scanned PDF, compress a copy and check legibility.',
     'gmail-large-attachment-drive-link'),
    ('photo-duplicates', '기기를 옮긴 뒤 중복 사진 후보를 비교하세요.', 'Compare possible duplicate photos after a transfer.',
     'android-iphone-migration-photo-import lost-iphone-google-photos-export iphone-storage-mac-large-files'),
    ('sha256-file-checksum-verifier', '백업 전후 파일의 SHA-256 값을 비교하세요.', 'Compare SHA-256 hashes before and after a backup.',
     'file-backup-321-strategy browser-localstorage-data-preservation ko:windows-reset-backup-word-recovery en:hwp-open-error-chrome-bookmark-backup'),
    ('privacy-redactor', '공유할 이미지 사본의 개인정보를 가리세요. PDF 원본과 위치 정보는 별도로 확인하세요.', 'Mask personal details in an image copy. Check PDF originals and location metadata separately.',
     'google-drive-restricted-sharing-guide iphone-photo-location-privacy pdf-black-box-not-redaction'),
    ('pdf-preflight', '인쇄할 PDF 사본의 페이지 크기를 점검하세요.', 'Check the page dimensions of a PDF copy before printing.',
     'fill-pdf-form-without-editing-original en:coupang-receipt-resume-template en:wired-internet-room-music-score'),
    ('spreadsheet-keyed-row-compare', '두 표를 붙여넣고 첫 열의 고유번호로 차이를 찾으세요.', 'Paste both tables and compare rows by the unique key in the first column.',
     'compare-excel-workbook-versions excel-highlight-duplicates-before-removing excel-workbook-combine merge-csv-with-different-columns'),
    ('csv-to-xlsx-text-converter', '원본 UTF-8 CSV를 텍스트 셀로 변환하세요.', 'Convert the original UTF-8 CSV to text cells.',
     'excel-csv-utf8-korean-garbled'),
    ('text-diff-checker', '수정 전후 원고를 비교해 빠뜨린 문장을 확인하세요.', 'Compare drafts for missing lines after revisions.',
     'find-repeated-phrases-in-manuscript webnovel-episode-foreshadowing-tracker'),
    ('expense-receipt-category-ledger', '영수증 내역을 항목별로 정리하세요.', 'Organize your receipt entries by category.',
     'ko:coupang-receipt-resume-template ko:naver-pay-receipt-family-tree-print medical-expense-receipts-us-tax-documents car-maintenance-service-records en:apartment-fees-holiday-budget'),
    ('tax-filing-document-checklist', '신고 자료 준비 목록을 점검하세요. 공제 가능 여부는 별도 확인이 필요합니다.', 'Review your filing document list. Verify eligibility separately.',
     'year-end-tax-preparation-2026 education-expense-year-end-tax-credit parents-dependent-basic-tax-deduction pension-savings-irp-tax-credit rent-tax-credit-missing-w2 rental-loan-repayment-tax-deduction-documents sme-employee-income-tax-reduction get-irs-tax-transcript-online request-federal-tax-filing-extension quarterly-estimated-tax-payments'),
    ('print-page-fit-calculator', '출력 전 용지 크기와 배율을 확인하세요.', 'Check paper size and scaling before printing.',
     'repeat-excel-header-rows-on-every-printed-page en:iphone-original-photo-handwriting-practice'),
    ('keyboard-switch-diagnostics', '중고 노트북의 키 입력도 확인해 보세요.', 'Check key input on the used laptop.',
     'used-laptop-inspection'),
    ('static-site-check', '게시 전 HTML에서 이미지 파일 경로가 빠졌는지 확인하세요.', 'Check for missing image files before publishing.',
     'write-alt-text-for-website-images'),
]

DESCRIPTION = re.compile(r'<meta name="description" content="([^"]*)"')

def article(page, en, slug, root, descriptions):
    lang = 'en' if en else 'ko'
    prefix = '/en/' if en else '/'
    other = '/' if en else '/en/'
    other_url = other+'blog/'+slug+'/'
    # The same slug may be used for different local subjects. Only follow
    # an explicit equivalent version in the editorial footer.
    if f'href="{other_url}" hreflang=' in page and (root/other_url.strip('/')/'index.html').is_file():
        page = page.replace(f'class="switch" href="{other}blog/"', f'class="switch" href="{other_url}"')
    if en:
        page = (page.replace('한국어 글 목록', 'Articles in Korean')
                .replace('Apple 지원 — HEIF 및 HEVC 미디어', 'Apple Support — HEIF and HEVC media')
                .replace('관세청 2026-11-02 해외직구 특별단속 안내', 'Korea Customs Service — Overseas purchase enforcement notice (2026-11-02)'))
    meta = DESCRIPTION.search(page)
    if meta and descriptions[unescape(meta[1])] > 1:
        original = unescape(meta[1])
        paragraphs = re.findall(r'<p[^>]*>([^<>]+)</p>',page)
        detail = next((unescape(p).strip() for p in paragraphs
                       if 42 <= len(unescape(p)) <= (160 if en else 115)
                       and unescape(p).strip() != original), None)
        if detail:
            for tag in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
                page = page.replace(tag+' content="'+meta[1]+'"',tag+' content="'+escape(detail, quote=True)+'"')
    if '/tools/' in page:
        return page
    cards = []
    for tool, ko_text, en_text, group in TASKS:
        if not {slug,lang+':'+slug}.intersection(group.split()):
            continue
        url = prefix+'tools/'+tool+'/'
        target = root/url.strip('/')/'index.html'
        if not target.exists():
            continue
        name = re.search('<title>(.*?)</title>',target.read_text())[1].split(' | ')[0]
        cards.append(f'<p>{en_text if en else ko_text}<br><a data-guide-tool href="{url}">{name} →</a></p>')
    if cards:
        heading = 'Try the next step' if en else '이어서 해보기'
        block = ('<section class="ab-next" style="margin:24px 0;padding:18px;border:1px solid #cbdcf3;'
                 'border-radius:14px;background:#f2f7ff;color:#16365c;overflow-wrap:anywhere">'
                 f'<h2>{heading}</h2>'+''.join(cards)+'</section>')
        page = page.replace('<div class="article-bottom">',block+'<div class="article-bottom">',1)
    return page

def tool_page(page, en, slug):
    home = HOST+('/en/' if en else '/')
    alternate = HOST+('/' if en else '/en/')+'tools/'+slug+'/'
    nav = (f'<nav class="ab-nav" aria-label="{"Site menu" if en else "사이트 메뉴"}">'
           f'<a href="{home}">ABREDA</a>'
           f'<a href="{home}new-tools/">{"Tools" if en else "도구"}</a>'
           f'<a href="{home}blog/">{"Guides" if en else "가이드"}</a>'
           f'<a href="{alternate}" hreflang="{"ko" if en else "en"}">{"한국어" if en else "English"}</a></nav>')
    # Replace legacy language bars, preserving tool-specific controls and notes.
    page = re.sub(r'<nav(?: class="tb-lang-switch"[^>]*)?>\s*<a[^>]*>[^<]*ABREDA</a>[^<]*<a[^>]*>[^<]*</a></nav>', '',page, count=1,flags=re.I)
    page = re.sub(r'<nav class="tb-lang-switch"[^>]*>.*?</nav>', '',page, count=1,flags=re.S)
    page = re.sub(r'<header><a href="https://abreda.com/(?:en/)?"[^>]*>[^<]*</a>(?:　<a [^>]*>[^<]*</a>)*', '<header>',page, count=1)
    page = page.replace('<header></header>', '').replace('<header><div class="wrap"></div></header>','')
    page = page.replace('<a class="brand" href="https://abreda.com/">Open or run</a>', '')
    if en:
        page = page.replace('<a href="https://abreda.com/">','<a href="https://abreda.com/en/">')
    page = re.sub(r'<body[^>]*>', lambda m:m[0]+nav,page,count=1)
    page = page.replace('</head>','<link rel="stylesheet" href="/ab-tools.css"><script defer src="/ab-tools.js"></script></head>',1)
    if slug in {'csv-column-extractor','csv-empty-row-remover','srt-sdh-cleaner','vtt-cleaner','jsonl-validator'}:
        if not en:
            for old,new in [('Unclosed quoted field','닫히지 않은 큰따옴표가 있습니다.'),
                            ('Choose at least one column','열을 하나 이상 선택하세요.'),
                            ('Input required','파일을 선택하거나 내용을 입력하세요.'),
                            ("note='Done'", "note='처리했습니다.'"), ("'Error: '","'오류: '"),
                            ("'Column '","'열 '"),("+' empty rows removed'", "+'개의 빈 행을 제거했습니다.'")]:
                page=page.replace(old,new)
        page = page.replace("function columns(){try{","function columns(){$('columns').replaceChildren();try{")
        page = page.replace("  clearResult();\n  try {\n    const source=await file.text();",
                            "  clearResult();\n  $('source').value='';$('columns').replaceChildren();\n  try {\n    const source=await file.text();")
        page = page.replace("$('run').onclick=run;", "$('columns').onchange=clearResult;\n$('run').onclick=run;")
    # Older inline calculators only have a ternary success path.
    if 'toolbox:complete' not in page:
        page = re.sub(r"(document.getElementById\('result'\).textContent=)(Number.isFinite\(v\)&&\([^?]+\))\?([^;]+);",
                      r"const valid=\2;\1valid?\3;if(valid)document.dispatchEvent(new Event('toolbox:complete'));",page)
    if 'const valid=Number.isFinite(v)' in page and "getElementById('calc').addEventListener('input'" not in page:
        page=page.replace("document.getElementById('calc').addEventListener('reset',", "document.getElementById('calc').addEventListener('input',()=>{document.getElementById('result').textContent='';});document.getElementById('calc').addEventListener('reset',")
    return page


def improve(out):
    for name in ('ab-tools.css','ab-tools.js'):
        (out/name).write_bytes(Path(__file__).with_name(name).read_bytes())
    pages = [p for pattern in ('tools/*/index.html','blog/*/index.html')
             for root in (out,out/'en') for p in root.glob(pattern)]
    descriptions = Counter(unescape(m[1]) for p in pages if (m:=DESCRIPTION.search(p.read_text())))
    for path in pages:
        slug = path.parent.name
        en = path.relative_to(out).parts[0]=='en'
        page = path.read_text()
        if path.parent.parent.name=='blog':
            updated = article(page,en,slug,out,descriptions)
        else:
            updated = tool_page(page,en,slug)
        if page!=updated:
            path.write_text(updated)
