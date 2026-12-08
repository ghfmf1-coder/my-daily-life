"""ABREDA-only public catalogue and ownership verification during editorial reform."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATEGORY_LABELS = json.loads("{\"ko\":{\"data\":\"데이터·엑셀\",\"documents\":\"PDF·문서\",\"images\":\"사진·이미지\",\"finance\":\"금융·세금·급여\",\"work\":\"업무·생산성\",\"home\":\"주거·생활\",\"tech\":\"디지털·IT\",\"creative\":\"글쓰기·영상·음악\",\"vehicle\":\"자동차·이동\",\"learning\":\"학습·게임·취미\",\"other\":\"기타\"},\"en\":{\"data\":\"Data & spreadsheets\",\"documents\":\"PDF & documents\",\"images\":\"Images & photography\",\"finance\":\"Money, tax & payroll\",\"work\":\"Work & productivity\",\"home\":\"Home & daily life\",\"tech\":\"Digital & IT\",\"creative\":\"Writing, video & audio\",\"vehicle\":\"Vehicles & travel\",\"learning\":\"Learning, games & hobbies\",\"other\":\"Other\"}}")
CATEGORY_MAP = json.loads("{\"csv-column-extractor\":\"data\",\"csv-empty-row-remover\":\"data\",\"csv-file-splitter\":\"data\",\"csv-merge-studio\":\"data\",\"csv-to-xlsx-text-converter\":\"data\",\"date-column-format-converter\":\"data\",\"spreadsheet-keyed-row-compare\":\"data\",\"text-to-columns-converter\":\"data\",\"line-sort-deduplicate\":\"data\",\"inventory-diff\":\"data\",\"option-combinations\":\"data\",\"survey-review\":\"data\",\"jsonl-validator\":\"data\",\"json-pretty-validator\":\"data\",\"document-scan-studio\":\"documents\",\"pdf-compressor\":\"documents\",\"pdf-page-workshop\":\"documents\",\"print-page-fit-calculator\":\"documents\",\"print-resolution-calculator\":\"documents\",\"label-sheet-maker\":\"documents\",\"submission-auditor\":\"documents\",\"quote-document-maker\":\"documents\",\"certificate-batch\":\"documents\",\"pdf-preflight\":\"documents\",\"epub-preflight\":\"documents\",\"lease-registry-diff\":\"documents\",\"aspect-ratio-calculator\":\"images\",\"camera-lens-check\":\"images\",\"color-contrast-audit\":\"images\",\"image-compress-lab\":\"images\",\"passport-photo-file-checker\":\"images\",\"privacy-redactor\":\"images\",\"detail-image-review\":\"images\",\"photo-contact-sheet\":\"images\",\"photo-duplicates\":\"images\",\"gem-photo-inspection\":\"images\",\"expense-receipt-category-ledger\":\"finance\",\"installment-payment-cost-calculator\":\"finance\",\"invoice-tax-breakdown-calculator\":\"finance\",\"payday-schedule-calendar\":\"finance\",\"paystub-net-payment-reconciliation\":\"finance\",\"prorated-rent-calculator\":\"finance\",\"rental-deposit-rent-cost-comparison\":\"finance\",\"tax-filing-document-checklist\":\"finance\",\"tax-settlement-balance-calculator\":\"finance\",\"seller-profit-math\":\"finance\",\"recurring-payment-finder\":\"finance\",\"unit-price-calculator\":\"finance\",\"discount-coupon-calculator\":\"finance\",\"invoice-reconcile\":\"finance\",\"purchase-three-way\":\"finance\",\"electricity-cost-comparison\":\"finance\",\"batch-production-yield\":\"work\",\"business-days-calculator\":\"work\",\"cut-plan-optimizer\":\"work\",\"dimensional-weight-calculator\":\"work\",\"fabric-length-calculator\":\"work\",\"group-order-summary\":\"work\",\"handover-checklist\":\"work\",\"meeting-cost-calculator\":\"work\",\"meeting-time-zone-planner\":\"work\",\"pto-accrual-calculator\":\"work\",\"shift-calendar\":\"work\",\"weekly-time-card-calculator\":\"work\",\"worktime-analyzer\":\"work\",\"class-schedule-check\":\"work\",\"event-seating\":\"work\",\"shipping-audit\":\"work\",\"tournament-maker\":\"work\",\"appliance-energy-calculator\":\"home\",\"aquarium-water-lab\":\"home\",\"concrete-volume-calculator\":\"home\",\"gravel-volume-calculator\":\"home\",\"meal-timeline\":\"home\",\"moving-truck-volume\":\"home\",\"paint-coverage-calculator\":\"home\",\"recipe-serving-calculator\":\"home\",\"room-layout-planner\":\"home\",\"soil-volume-calculator\":\"home\",\"tile-quantity-calculator\":\"home\",\"wallpaper-roll-calculator\":\"home\",\"warranty-deadline-tracker\":\"home\",\"water-tank-volume\":\"home\",\"move-evidence\":\"home\",\"moving-boxes\":\"home\",\"base64-text-codec\":\"tech\",\"battery-runtime-calculator\":\"tech\",\"bulk-file-renamer\":\"tech\",\"download-storage-calculator\":\"tech\",\"file-transfer-time-calculator\":\"tech\",\"keyboard-switch-diagnostics\":\"tech\",\"regex-tester\":\"tech\",\"screen-pixel-density\":\"tech\",\"secure-password-maker\":\"tech\",\"sha256-file-checksum-verifier\":\"tech\",\"share-qr-card\":\"tech\",\"unix-time-converter\":\"tech\",\"url-component-codec\":\"tech\",\"static-site-check\":\"tech\",\"stl-print-check\":\"tech\",\"guitar-tuner\":\"creative\",\"manuscript-lens\":\"creative\",\"markdown-preview-lite\":\"creative\",\"novel-planner\":\"creative\",\"reading-time-calculator\":\"creative\",\"srt-sdh-cleaner\":\"creative\",\"subtitle-sync-studio\":\"creative\",\"text-case-converter\":\"creative\",\"text-diff-checker\":\"creative\",\"text-to-speech\":\"creative\",\"vtt-cleaner\":\"creative\",\"word-character-counter\":\"creative\",\"audio-quality\":\"creative\",\"shotlist-maker\":\"creative\",\"show-cues\":\"creative\",\"silence-finder\":\"creative\",\"video-delivery-check\":\"creative\",\"webtoon-preflight\":\"creative\",\"svg-laser-check\":\"creative\",\"dst-embroidery\":\"creative\",\"business-mileage-log-generator\":\"vehicle\",\"commute-time-calculator\":\"vehicle\",\"fuel-cost-calculator\":\"vehicle\",\"used-car-inspection\":\"vehicle\",\"trip-supplies\":\"vehicle\",\"card-grading-lab\":\"learning\",\"comic-condition-lab\":\"learning\",\"crossword-puzzle-maker\":\"learning\",\"graphing-calculator\":\"learning\",\"interactive-periodic-table\":\"learning\",\"minecraft-skin-editor\":\"learning\",\"pace-speed-converter\":\"learning\",\"random-wheel-spinner\":\"learning\",\"reaction-time-test\":\"learning\",\"sneaker-condition-lab\":\"learning\",\"sudoku-solver\":\"learning\",\"vinyl-condition-lab\":\"learning\",\"watch-inspection-lab\":\"learning\",\"wordle-solver\":\"learning\",\"world-map-quiz\":\"learning\",\"exam-variants\":\"learning\",\"question-similarity\":\"learning\"}")

def category_for(slug):
    return CATEGORY_MAP.get(slug, 'other')

def apply_verification(out):
    config = json.loads((ROOT/'ops'/'ads-config.json').read_text(encoding='utf-8'))
    publisher = config.get('publisherId')
    if not isinstance(publisher,str) or not re.fullmatch(r'pub-[0-9]{16}',publisher):
        raise ValueError('Invalid existing AdSense publisher ID')
    if config.get('enabled') is not False:
        raise ValueError('Ad unit placement must remain disabled during quality reform')
    expected = 'google.com, '+publisher+', DIRECT, f08c47fec0942fa0\n'
    (out/'ads.txt').write_text(expected,encoding='utf-8')
    tag = '<meta name="google-adsense-account" content="ca-'+publisher+'">'
    loader_url = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
    loader = '<script async src="'+loader_url+'?client=ca-'+publisher+'" crossorigin="anonymous"></script>'
    homepages = {out/'index.html', out/'en/index.html'}
    review_enabled = config.get('reviewSnippetEnabled') is True
    for page in homepages:
        html = page.read_text(encoding='utf-8')
        if 'name="google-adsense-account"' in html:
            if html.count(tag)!=1:
                raise ValueError('Unexpected verification meta tag: '+str(page))
        else:
            html,n=re.subn(r'</head\s*>',lambda m:tag+'\n'+m.group(0),html,count=1,flags=re.I)
            if n!=1: raise ValueError('Missing head for verification: '+str(page))
        if review_enabled and loader_url not in html:
            html,n=re.subn(r'</head\s*>',lambda m:loader+'\n'+m.group(0),html,count=1,flags=re.I)
            if n!=1: raise ValueError('Missing head for review snippet: '+str(page))
        page.write_text(html,encoding='utf-8')
    # Owner-authorized review snippet only. Reject foreign, duplicate or out-of-scope loaders.
    for page in out.rglob('*.html'):
        html=page.read_text(encoding='utf-8')
        if review_enabled and page in homepages:
            head=re.search(r'<head\b[^>]*>(.*?)</head\s*>',html,flags=re.I|re.S)
            if not head or loader not in head.group(1) or html.count(loader_url)!=1:
                raise ValueError('Unexpected review snippet: '+str(page))
        elif loader_url in html:
            raise ValueError('Unexpected advertising loader: '+str(page))
