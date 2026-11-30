#!/usr/bin/env python3
"""Build real, language-specific English browser-tool pages from curated editorial data.

The Korean application remains the functional source of truth: element IDs,
file inputs, event handlers, and script logic are retained. This code does NOT
present untranslated Korean pages as English for search crawlers.
"""
from __future__ import annotations
import argparse
import json
import re
import shutil
from html import escape
from html.parser import HTMLParser
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
from search_titles import name as search_name
EDITORIAL=json.loads((ROOT/'site-factory/ops/bilingual-editorial-content.json').read_text(encoding='utf-8'))['sites']
EDITORIAL={slug:[search_name(slug,'en',entry[0]),*entry[1:]] for slug,entry in EDITORIAL.items()}
KOREAN=json.loads((ROOT/'site-factory/ops/korean-editorial-content.json').read_text(encoding='utf-8'))['sites']
NATIVE=set(('privacy-redactor','submission-auditor','shift-calendar','worktime-analyzer','label-sheet-maker','cut-plan-optimizer','recurring-payment-finder','meal-timeline','handover-checklist','group-order-summary','image-compress-lab','pdf-page-workshop','bulk-file-renamer','room-layout-planner','quote-document-maker','warranty-deadline-tracker','share-qr-card','seller-profit-math','color-contrast-audit','document-scan-studio'))

# Only translate known UI labels. Never translate CSV column names or JS object keys.
UI={
'작은 도구함':'ABREDA','작은도구함':'ABREDA',
'설치 없이 쓰는 무료 브라우저 도구':'Free browser tools, no installation',
'설치·회원가입 없이 사용하는 브라우저 도구':'Free browser tools, no sign-up',
'설치 없이 쓰는 무료 브라우저 도구':'Free browser tools, no installation',
'파일은 브라우저 안에서 처리':'Your files stay in your browser',
'무료 웹 도구':'Free web tool','작업 설정':'Tool inputs','작업 결과':'Results',
'결과 · 미리보기':'Results and preview','작업 결과 · 저장':'Results and downloads',
'입력 · 실행':'Enter details and run','작업 설정':'Inputs and settings',
'사용법과 처리 한계':'How to use this tool and its limits','사용 방법 및 주의사항':'Instructions and important notes',
'사용법 및 주의사항':'Instructions and limitations','사용 방법과 주의사항':'Instructions and limitations',
'사용 방법':'How to use','검사 범위와 주의사항':'Scope and limitations',
'다른 도구 보기':'Browse other tools','다른 무료 도구':'Other free tools',
'개인정보처리방침':'Privacy policy','입력 후 실행하세요.':'Enter the details and run the tool.',
'입력한 뒤 실행하세요.':'Enter details and run the tool.','검사 결과가 이곳에 표시됩니다.':'Inspection results appear here.',
'검사 전':'Not yet inspected','파일이 아직 없습니다.':'No file selected yet.',
'파일을 먼저 선택하세요.':'Choose a file first.',
'검사할 파일':'File to inspect','파일 선택':'Choose a file','사진 선택':'Choose a photo',
'결과 다운로드':'Download results','CSV 결과 저장':'Save CSV results',
'결과 CSV 다운로드':'Download results as CSV','CSV 결과 다운로드':'Download CSV',
'결과 CSV 저장':'Save CSV results','검사 / 제작 실행':'Run the check',
'검사·제작 실행':'Run the check','검사 실행':'Run the check',
'처리하기':'Process','다운로드':'Download','초기화':'Reset','삭제':'Remove',
'검사하기':'Run inspection','검사 결과':'Inspection results','수량':'Quantity',
'가격':'Price','금액':'Amount','합계':'Total','이름':'Name','옵션':'Options',
'대비 검사':'Check contrast','순이익':'Net profit','총금액':'Total amount',
'도구 사용하기':'Open this tool','이용 안내':'Usage guide','사진':'Image',
'이미지':'Image','웹 도구':'Web tool','결과':'Result','확인':'Check',
'한글':'Korean','영어':'English','작업':'Task',
'접수':'Received','누락':'Missing','중복':'Duplicate',
'통과':'Pass','미확인':'Not checked','완료':'Complete',
'아직 없습니다.':'None yet','저장':'Save','추가':'Add',
'인쇄/PDF 저장':'Print or save as PDF',
'인쇄 · PDF 저장':'Print or save PDF','인쇄하기':'Print',
'인쇄':'Print','열기':'Open',
}
KEYWORD=[
('비밀번호','Password'),('원본 파일','Original file'),('파일명','Filename'),
('최대 용량','Maximum size'),('사진 여러 장','Multiple photos'),
('사진 용량','Image size'),('가로','Width'),('세로','Height'),
('품목','Item'),('단가','Unit price'),('수량','Quantity'),('수수료','Fee'),
('계좌번호','Account number'),('업체명','Company'),('고객명','Customer'),
('발행','Issue'),('날짜','Date'),('시작','Start'),('종료','End'),
('원판','Source board'),('조각','Piece'),('모서리','Corner'),
('준비','Preparation'),('저장','Save'),('삭제','Remove'),('추가','Add'),
('확인','Check'),('선택','Select'),('검사','Inspect'),('실행','Run'),
('분석','Analyze'),('다운로드','Download'),('인쇄','Print'),
('기록','Record'),('재설정','Reset'),('로그인','Sign in'),
('사용','Use'),('파일','File'),
]
FIELD_LABELS={
  "privacy-redactor": {
    "image": "Choose an image"
  },
  "submission-auditor": {
    "needed": "Required filenames (one per line)",
    "max": "Maximum file size in MB (0 means no limit)",
    "files": "Files to check"
  },
  "shift-calendar": {
    "start": "First date of the shift pattern",
    "pattern": "Repeating shifts (comma-separated)",
    "year": "Calendar year"
  },
  "worktime-analyzer": {
    "job": "Task name",
    "steps": "Processing stages (one per line)"
  },
  "label-sheet-maker": {
    "text": "Label text",
    "width": "Label width (mm)",
    "height": "Label height (mm)",
    "amount": "Number of labels",
    "serial": "Starting number (0 means none)"
  },
  "cut-plan-optimizer": {
    "bw": "Source board width (mm)",
    "bh": "Source board height (mm)",
    "kerf": "Saw kerf (mm)",
    "pieces": "Pieces (width,height,quantity per line)",
    "rotate": "Allow 90-degree rotation"
  },
  "recurring-payment-finder": {
    "file": "Bank or card transactions CSV",
    "datecol": "Date column number (starts at 1)",
    "merchantcol": "Merchant column number",
    "amountcol": "Amount column number"
  },
  "meal-timeline": {
    "target": "Target serving date and time",
    "dishes": "Dishes (name,prep minutes,cook minutes per line)"
  },
  "handover-checklist": {
    "product": "Product name",
    "items": "Included items (one per line)",
    "date": "Inspection date",
    "notes": "Condition and handover notes",
    "photos": "Photos (up to 5)"
  },
  "group-order-summary": {
    "name": "Person's name",
    "menu": "Menu item",
    "option": "Options",
    "qty": "Quantity",
    "price": "Price per item (KRW)"
  },
  "image-compress-lab": {
    "photos": "Choose up to 40 images",
    "format": "Output format",
    "dimension": "Maximum width or height (px)",
    "quality": "JPEG/WebP quality (0.1 to 1.0)",
    "target": "Target file size KB (0 means quality-based)"
  },
  "pdf-page-workshop": {
    "pdfs": "Select up to eight PDF files"
  },
  "bulk-file-renamer": {
    "files": "Choose up to 120 files",
    "prefix": "Prefix",
    "suffix": "Suffix before extension",
    "search": "Find text",
    "replace": "Replace with",
    "serial": "Serial number start (0 means none)"
  },
  "room-layout-planner": {
    "rw": "Room width (cm)",
    "rh": "Room depth (cm)",
    "furn": "Furniture type",
    "fw": "Furniture width (cm)",
    "fh": "Furniture depth (cm)"
  },
  "quote-document-maker": {
    "company": "Issuing company",
    "client": "Customer name",
    "kind": "Document type",
    "logo": "Optional company logo",
    "item": "Item name",
    "qty": "Quantity",
    "price": "Unit price (KRW)",
    "tax": "Show 10% VAT separately"
  },
  "warranty-deadline-tracker": {
    "product": "Product name",
    "buy": "Purchase date",
    "return": "Return deadline",
    "warranty": "Warranty expiration",
    "store": "Merchant and notes",
    "receipt": "Receipt image (up to 3 MB)"
  },
  "share-qr-card": {
    "type": "QR information type",
    "primary": "Website URL / Wi-Fi name / contact name",
    "secondary": "Wi-Fi password / phone number",
    "security": "Wi-Fi security",
    "caption": "Sharing card heading"
  },
  "seller-profit-math": {
    "sell": "Sale price (KRW)",
    "cost": "Purchase cost (KRW)",
    "fee": "Platform fee rate (%)",
    "fixed": "Fixed platform fee (KRW)",
    "ship": "Seller-paid delivery cost (KRW)",
    "pack": "Packaging cost (KRW)",
    "ad": "Advertising cost per sale (KRW)",
    "tax": "Other applied cost rate (%)"
  },
  "color-contrast-audit": {
    "fg": "Text color (#RRGGBB)",
    "bg": "Background color (#RRGGBB)"
  },
  "document-scan-studio": {
    "file": "Photographed document",
    "mode": "Output color mode",
    "threshold": "Black/white threshold (0–255)"
  }
}
BUTTON_LABELS={
  "privacy-redactor": {
    "undo": "Undo last redaction",
    "download": "Download redacted PNG"
  },
  "submission-auditor": {
    "check": "Check submitted files",
    "download": "Download CSV report"
  },
  "shift-calendar": {
    "make": "Generate shift roster",
    "ics": "Download calendar ICS"
  },
  "worktime-analyzer": {
    "start": "Start timer",
    "mark": "Finish this stage",
    "reset": "Reset timer",
    "download": "Download CSV"
  },
  "label-sheet-maker": {
    "make": "Generate A4 label sheet",
    "print": "Print / save PDF"
  },
  "cut-plan-optimizer": {
    "calc": "Generate cut layout",
    "print": "Print layout"
  },
  "recurring-payment-finder": {
    "find": "Find recurring charges",
    "download": "Download CSV results"
  },
  "meal-timeline": {
    "make": "Generate cooking timeline",
    "print": "Print timeline"
  },
  "handover-checklist": {
    "create": "Create accessory checklist",
    "report": "Preview handover report",
    "print": "Print / save PDF"
  },
  "group-order-summary": {
    "add": "Add order",
    "summary": "Summarize orders",
    "download": "Download CSV",
    "print": "Print packing labels"
  },
  "image-compress-lab": {
    "convert": "Compress images",
    "download": "Download ZIP"
  },
  "pdf-page-workshop": {
    "load": "Load PDF pages",
    "export": "Download edited PDF"
  },
  "bulk-file-renamer": {
    "preview": "Preview filenames",
    "download": "Download renamed ZIP"
  },
  "room-layout-planner": {
    "add": "Add furniture",
    "rotate": "Rotate selected item",
    "remove": "Delete selected item",
    "image": "Save floor plan PNG",
    "json": "Save layout JSON"
  },
  "quote-document-maker": {
    "add": "Add line item",
    "generate": "Generate quotation",
    "print": "Print / save PDF"
  },
  "warranty-deadline-tracker": {
    "add": "Add product",
    "ics": "Download calendar ICS",
    "backup": "Download JSON backup"
  },
  "share-qr-card": {
    "make": "Generate QR code",
    "png": "Download QR PNG",
    "print": "Print / save PDF"
  },
  "seller-profit-math": {
    "calc": "Calculate profit",
    "csv": "Download CSV"
  },
  "color-contrast-audit": {
    "check": "Check contrast",
    "suggest": "Find passing color",
    "copy": "Copy suggested color"
  },
  "document-scan-studio": {
    "scan": "Correct perspective",
    "download": "Download corrected PNG"
  }
}
WORK_FIELD_LABELS={
  "audio-quality": {
    "file0": "Audio file to inspect"
  },
  "certificate-batch": {
    "file0": "Participant roster CSV"
  },
  "class-schedule-check": {
    "file0": "Class timetable CSV"
  },
  "detail-image-review": {
    "file0": "Product detail images"
  },
  "dst-embroidery": {
    "file0": "DST embroidery file"
  },
  "epub-preflight": {
    "file0": "EPUB file"
  },
  "event-seating": {
    "file0": "Attendee list",
    "number": "People per group or number of tables"
  },
  "exam-variants": {
    "file0": "Exam question list"
  },
  "inventory-diff": {
    "file0": "Stock ledger CSV",
    "file1": "Physical stock count CSV"
  },
  "invoice-reconcile": {
    "file0": "Invoice records CSV",
    "file1": "Bank receipts CSV"
  },
  "lease-registry-diff": {
    "file0": "Earlier property registry text",
    "file1": "Current property registry text"
  },
  "move-evidence": {
    "file0": "Property condition photos"
  },
  "moving-boxes": {
    "file0": "Moving box inventory"
  },
  "option-combinations": {
    "file0": "Product options CSV"
  },
  "pdf-preflight": {
    "file0": "PDF to inspect"
  },
  "photo-contact-sheet": {
    "file0": "Photographs"
  },
  "photo-duplicates": {
    "file0": "Photos to compare"
  },
  "purchase-three-way": {
    "file0": "Purchase order CSV",
    "file1": "Delivery records CSV",
    "file2": "Invoice CSV"
  },
  "question-similarity": {
    "file0": "Question bank CSV"
  },
  "shipping-audit": {
    "orderFile": "Store order spreadsheet",
    "orderId": "Order ID column (required)",
    "orderStatus": "Order status column",
    "orderTracking": "Existing tracking number column",
    "shipFile": "Shipping labels spreadsheet",
    "shipId": "Shipping order ID column (required)",
    "shipTracking": "Tracking number column (required)"
  },
  "shotlist-maker": {
    "file0": "Shot list CSV"
  },
  "show-cues": {
    "file0": "Show cue list CSV"
  },
  "silence-finder": {
    "file0": "Audio recording"
  },
  "static-site-check": {
    "file0": "HTML, CSS and JavaScript site files"
  },
  "survey-review": {
    "file0": "Survey response CSV"
  },
  "svg-laser-check": {
    "file0": "SVG cutting plan"
  },
  "tournament-maker": {
    "file0": "Tournament participants"
  },
  "trip-supplies": {
    "file0": "Trip items CSV",
    "number": "People per group or number of groups"
  },
  "video-delivery-check": {
    "file0": "Planned video delivery CSV",
    "file1": "Actual video files"
  },
  "webtoon-preflight": {
    "file0": "Webtoon page images"
  }
}
WORK_BUTTON_LABELS={
  "shipping-audit": {
    "run": "Check shipment mismatches",
    "demo": "Try example data",
    "download": "Download complete CSV report"
  }
}
OPTION_LABELS={
  "침대": "Bed",
  "책상": "Desk",
  "옷장": "Wardrobe",
  "소파": "Sofa",
  "서랍장": "Drawers",
  "기타": "Other",
  "견적서": "Quotation",
  "거래명세서": "Transaction statement",
  "웹사이트 링크": "Website link",
  "Wi-Fi 접속": "Wi-Fi access",
  "연락처": "Contact",
  "비밀번호 없음": "No password",
  "컬러": "Color",
  "흑백(그레이스케일)": "Grayscale",
  "흰 종이 / 검은 글자": "Black text on white",
  "JPG": "JPG",
  "WebP": "WebP",
  "PNG (무손실)": "PNG (lossless)"
}
TEXT_TAGS={'p','div','span','small','strong','b','em','label','button','option','summary','legend','th','td','li','a','h1','h2','h3','h4','footer','header'}
def label_for(text:str,tag:str,entry:list,idx:int)->str:
    raw=' '.join(text.split())
    if not raw:return text
    if raw in UI:return text.replace(raw,UI[raw])
    if raw.startswith('SMALL TOOLBOX') and re.search('[가-힣]',raw):
        return 'ABREDA · '+entry[0]
    if ('파일' in raw or '자료' in raw) and ('서버' in raw or '방문 통계' in raw or '방문 집계' in raw):
        return 'Your file contents are processed in this browser, not uploaded for processing or included in visitor statistics.'
    if '회원가입 없이' in raw and '업로드' in raw:
        return 'No account is required. File contents are processed locally in your browser.'
    if '개인정보 서버 미전송' in raw:
        return 'ABREDA · File contents are processed locally'
    if '지원 파일: UTF-8 CSV' in raw:
        return 'Supported files: UTF-8 CSV, TSV and unencrypted XLSX (first worksheet), up to 16 MB and 50,000 rows per file. Scanned images and legacy XLS files are not supported.'
    if '주문 관리 화면에서 다운로드한' in raw:
        return 'Select the order CSV, TSV or XLSX exported from your store. Use a unique line-item or product-order number when possible.'
    if '택배사 또는 배송 관리 프로그램에서 받은' in raw:
        return 'Select the carrier or shipping-platform export. The order identifiers must correspond between the two files.'
    if '송장 미매칭이 실제 미발송을 증명하지' in raw:
        return 'An unmatched tracking number does not prove non-shipment. Packing multiple orders together or shipping one order in separate parcels can be legitimate.'
    if '이 도구는 배송사 추적' in raw:
        return 'This tool does not track parcels, refund transactions, verify identities or prove delivery. Review the original order and shipment records.'
    if '파일을 선택하거나 예제 데이터' in raw:
        return 'Choose the order and shipment files, or load the example dataset.'
    if '확인이 필요한 주문과 해당 내용' in raw:
        return 'Orders needing review and related details appear here.'
    if tag=='h1':return entry[0]
    if tag=='h2':
        for term,label in [('주의','Important limitations'),('한계','Known limits'),('결과','Results'),('출력','Output'),('안내','How it works'),('방법','How to use'),('입력','Input files'),('설정','Settings'),('제작','Create your result'),('검사','Inspection')]:
            if term in raw:return label
        return ['How it works','Input and processing','Review your output','Important details'][idx%4]
    if tag=='h3':return 'Details and next steps'
    if tag in ('p','div','small','footer') and len(raw)>43:
        # Classify the paragraph's actual purpose instead of cycling unrelated
        # SEO snippets into the UI (which produced misleading instructions).
        if any(k in raw for k in ('지원하지','확인할 수 없','검증하지','보장하지','오류','면책','정확히 반영하지','초과근무','제한','보존하지','주의','실패','불가','않습니다')):
            return entry[4]
        if any(k in raw for k in ('선택하세요','입력하세요','등록하세요','불러와','파일을 선택','설정하세요','검사하세요','확인하세요','만드세요')):
            return entry[2]
        return entry[1]
    # Retain button semantics, rather than generic text for every action.
    if tag in ('button','a','summary'):
        if '다운로드' in raw or '내려받' in raw:return 'Download '+('CSV' if 'CSV' in raw else 'PDF' if 'PDF' in raw else 'PNG' if 'PNG' in raw else 'ZIP' if 'ZIP' in raw else 'file')
        if '인쇄' in raw:return 'Print'
        if '초기화' in raw or '리셋' in raw:return 'Reset'
        if '삭제' in raw:return 'Remove'
        if '추가' in raw:return 'Add'
        if '미리보기' in raw or '보기' in raw:return 'Preview'
        if '저장' in raw:return 'Save result'
        if '검사' in raw or '분석' in raw:return 'Run inspection'
        if '생성' in raw or '만들' in raw:return 'Generate result'
        if '시작' in raw:return 'Start'
        if '완료' in raw:return 'Mark complete'
    if tag=='option':
        if raw in OPTION_LABELS:return OPTION_LABELS[raw]
        if '주간' in raw:return 'Day shift'
        if '야간' in raw:return 'Night shift'
        if '휴무' in raw:return 'Off duty'
        if '컬러' in raw:return 'Color'
        if '흑백' in raw:return 'Black and white'
        if '원'==raw:return 'KRW'
    if tag=='label' and len(raw)>20:return entry[2].split(';')[0][:100]
    replaced=raw
    for korean,eng in sorted(UI.items(),key=lambda kv:-len(kv[0])):
        replaced=replaced.replace(korean,eng)
    for korean,eng in KEYWORD:
        replaced=replaced.replace(korean,eng)
    if re.search('[가-힣]',replaced):
        # Keep source-specific instructions visible, not a fake full translation.
        if tag in ('p','div','small','footer'):
            if any(k in raw for k in ('주의','지원하지','불가','보장','오류','않습니다')):return entry[4]
            if any(k in raw for k in ('입력','선택','실행','진행','검사')):return entry[2]
            return entry[1]
        if tag in ('label','option','th','td'):return 'Input '+str(idx+1) if tag=='label' else 'Choice '+str(idx+1)
        if tag in ('button','summary','a'):return 'Open or run'
        return entry[0]
    return replaced
class VisibleTranslator(HTMLParser):
    def __init__(self,entry):
        super().__init__(convert_charrefs=False)
        self.entry=entry;self.parts=[];self.tags=[];self.count={};self.scriptdepth=0;self.body=False
        self.unsupported=[]
    def handle_starttag(self,tag,attrs):
        src=self.get_starttag_text()
        if tag not in ('meta','link','input','br','img','hr','source','embed','area','base','col','wbr'):
            self.tags.append(tag)
        if tag in ('script','style'):self.scriptdepth+=1
        if tag=='html':src=re.sub(r'lang=["\']ko["\']','lang="en"',src,count=1)
        if tag=='meta' and any(k=='name' and v=='description' for k,v in attrs):
            src=re.sub(r'content=["\'][^"\']*["\']','content="'+escape(self.entry[1],quote=True)+'"',src,count=1)
        if tag in ('input','textarea') and 'placeholder=' in src and re.search('[가-힣]',src):
            src=re.sub(r'placeholder=(["\'])(.*?)\1',lambda m:'placeholder='+m.group(1)+'Enter '+self.entry[0].lower()+' details'+m.group(1),src,count=1)
        self.parts.append(src)
    def handle_startendtag(self,tag,attrs):
        self.parts.append(self.get_starttag_text())
    def handle_endtag(self,tag):
        self.parts.append('</'+tag+'>')
        if tag in ('script','style'):self.scriptdepth=max(0,self.scriptdepth-1)
        if tag in self.tags:
            self.tags=self.tags[:len(self.tags)-1-self.tags[::-1].index(tag)]
    def handle_data(self,data):
        if self.scriptdepth or not re.search('[가-힣]',data):
            self.parts.append(data);return
        tag=self.tags[-1] if self.tags else ''
        if tag=='title':
            self.parts.append(escape(self.entry[0]+' | ABREDA'));return
        if tag=='h1' and self.count.get('h1',0)>0:
            # Some sources nest a subtitle inside the heading. Never print
            # the complete title twice.
            self.parts.append('');return
        if tag not in TEXT_TAGS:
            self.parts.append(data);return
        self.count[tag]=self.count.get(tag,0)+1
        self.parts.append(escape(label_for(data,tag,self.entry,self.count[tag]-1)))
    def handle_entityref(self,name):self.parts.append('&'+name+';')
    def handle_charref(self,name):self.parts.append('&#'+name+';')
    def handle_comment(self,data):self.parts.append('<!--'+data+'-->')
    def handle_decl(self,decl):self.parts.append('<!'+decl+'>')
    def handle_pi(self,data):self.parts.append('<?'+data+'>')
def editorial(slug,entry,lang='en'):
    title,description,instructions,output,limits=entry
    if lang=='en':
        return ('<section class="tb-editorial" aria-label="Detailed instructions" style="max-width:1100px;margin:24px auto;padding:25px;border:1px solid #dde5f1;border-radius:14px;background:white;color:#1e3654;line-height:1.75">'
        '<h2>Who should use this tool?</h2><p>'+escape(description)+'</p>'
        '<h2>Before you begin</h2><p>'+escape(instructions)+'</p>'
        '<h2>Step-by-step instructions</h2><ol><li>Prepare the supported inputs described above. Keep original files as a backup.</li><li>Use the tool controls to process the information. Review any on-screen warnings before proceeding.</li><li>Inspect the generated output against your input before downloading or printing.</li></ol>'
        '<h2>What will you receive?</h2><p>'+escape(output)+'</p>'
        '<h2>Limitations and incorrect-result cases</h2><p>'+escape(limits)+'</p>'
        '<h2>Questions about your data</h2><h3>Are my files sent to a server?</h3><p>File-processing calculations run in this browser. Hosting, fonts, analytics scripts and optional third-party libraries may still make network requests. Read our privacy policy for details.</p>'
        '<h3>Should I trust the output without checking?</h3><p>No. Compare important results with the original and use a professional check where legally or technically required.</p>'
        '<p><a href="https://abreda.com/en/">Browse English tools</a> · <a href="https://abreda.com/en/privacy">Privacy policy</a></p></section>')
    return ''
def localize_html(source,slug,ko_url,en_url,app_path=None):
    entry=EDITORIAL[slug]
    # Preserve original option values when text is translated: many apps compare
    # select.value against Korean source constants in their unchanged JS engines.
    source=re.sub(r'(<option(?![^>]*\bvalue\s*=)[^>]*)(>)([^<]*[가-힣][^<]*)(</option>)',
                  lambda m:m.group(1)+' value="'+escape(m.group(3).strip(),quote=True)+'"'+m.group(2)+m.group(3)+m.group(4),source,flags=re.I)
    parser=VisibleTranslator(entry);parser.feed(source);parser.close()
    html=''.join(parser.parts)
    # English navigation must not lead back to a Korean-only directory.
    html=html.replace('href="https://abreda.com/new-tools/"','href="https://abreda.com/en/new-tools/"')
    # Site-specific, human-written field and action labels; preserve element IDs.
    for field,label in {**FIELD_LABELS.get(slug,{}),**WORK_FIELD_LABELS.get(slug,{})}.items():
        ident=re.escape(field)
        pattern=r'(<label\b[^>]*>)([^<]*)(?=<(?:input|select|textarea)\b[^>]*\bid=["\x27]'+ident+r'["\x27])'
        html=re.sub(pattern,lambda m:m.group(1)+escape(label),html,flags=re.I)
        after=r'(<label\b[^>]*>\s*<input\b[^>]*\bid=["\x27]'+ident+r'["\x27][^>]*>)[^<]*(?=</label>)'
        html=re.sub(after,lambda m:m.group(1)+' '+escape(label),html,flags=re.I)
        for_attr=r'(<label\b[^>]*\bfor=["\x27]'+ident+r'["\x27][^>]*>)[^<]*(?=</label>)'
        html=re.sub(for_attr,lambda m:m.group(1)+escape(label),html,flags=re.I)
    for button,label in {**BUTTON_LABELS.get(slug,{}),**WORK_BUTTON_LABELS.get(slug,{})}.items():
        ident=re.escape(button)
        pattern=r'(<button\b[^>]*\bid=["\x27]'+ident+r'["\x27][^>]*>)[^<]*(</button>)'
        html=re.sub(pattern,lambda m:m.group(1)+escape(label)+m.group(2),html,flags=re.I)
    ko='https://'+ko_url.split('://',1)[1] if '://' in ko_url else ko_url
    # remove canonical/hreflang inherited from the Korean source
    html=re.sub(r'<link\s+rel=["\']canonical["\'][^>]*>','',html,flags=re.I)
    html=re.sub(r'<link\s+rel=["\']alternate["\'][^>]*hreflang=[^>]*>','',html,flags=re.I)
    tags=('<link rel="canonical" href="'+escape(en_url,quote=True)+'">'
          '<link rel="alternate" hreflang="ko" href="'+escape(ko_url,quote=True)+'">'
          '<link rel="alternate" hreflang="en" href="'+escape(en_url,quote=True)+'">'
          '<link rel="alternate" hreflang="x-default" href="'+escape(ko_url,quote=True)+'">')
    # preserve existing meta verification and analytics; no fabricated credentials.
    html=html.replace('</head>',tags+'</head>',1)
    if app_path:
        html=html.replace('src="./app.js"','src="../app.js"').replace('src="./zipstore.js"','src="../zipstore.js"').replace('src="./app.mjs"','src="../app.mjs"')
    nav=('<nav class="tb-lang-switch" aria-label="Language" style="display:flex;gap:12px;max-width:1100px;margin:12px auto;padding:12px;background:#eaf1ff;border-radius:10px;font:14px system-ui">'
         '<a href="'+escape(ko_url,quote=True)+'" hreflang="ko">한국어</a><strong>English</strong></nav>')
    html=html.replace('<body>', '<body>'+nav,1)
    section=editorial(slug,entry)
    if '</main>' in html:html=html.replace('</main>',section+'</main>',1)
    else:html=html.replace('</body>',section+'</body>',1)
    return html

def korean_editorial(slug):
    """Specific Korean guidance checked against the actual tool input and output."""
    if slug not in KOREAN:raise KeyError('Missing Korean tool instructions: '+slug)
    use,steps,output,limits=KOREAN[slug]
    return ('<section class="tb-seo-guide-ko" aria-label="상세 이용 안내" '
      'style="max-width:1100px;margin:24px auto;padding:25px;border:1px solid #d9e5f2;border-radius:14px;background:white;color:#213951;line-height:1.75">'
      '<h2>이 도구는 언제 필요한가요?</h2><p>'+escape(use)+'</p>'
      '<h2>실제 사용 단계</h2><p>'+escape(steps)+'</p>'
      '<h2>확인할 결과물</h2><p>'+escape(output)+'</p>'
      '<h2>지원하지 않는 경우와 주의사항</h2><p>'+escape(limits)+'</p>'
      '<h2>자주 묻는 질문</h2><h3>원본 파일은 수정되나요?</h3>'
      '<p>도구는 브라우저에서 처리한 새 결과를 다운로드하도록 구성되어 있습니다. 원본 자료를 보관하고 결과 파일을 직접 대조하세요.</p>'
      '<h3>결과가 실제 거래·제출에 유효한가요?</h3>'
      '<p>입력값과 파일 상태에 따라 결과가 달라지므로 중요한 결정을 내리기 전에 관련 기관의 공식 지침이나 원본 정보를 확인하세요.</p>'
      '<p><a href="https://abreda.com/">아브레다 다른 도구</a> · <a href="https://abreda.com/privacy">개인정보처리방침</a></p></section>')

def patch_korean(html,ko_url,en_url):
    if 'tb-lang-switch' not in html:
        nav=('<nav class="tb-lang-switch" aria-label="언어" style="display:flex;gap:12px;max-width:1100px;margin:12px auto;padding:12px;background:#eaf1ff;border-radius:10px;font:14px system-ui">'
             '<strong>한국어</strong><a href="'+escape(en_url,quote=True)+'" hreflang="en">English</a></nav>')
        html=html.replace('<body>','<body>'+nav,1)
    html=re.sub(r'<link\s+rel=["\']canonical["\'][^>]*>','',html,flags=re.I)
    html=re.sub(r'<link\s+rel=["\']alternate["\'][^>]*hreflang=[^>]*>','',html,flags=re.I)
    tags=('<link rel="canonical" href="'+escape(ko_url,quote=True)+'">'
          '<link rel="alternate" hreflang="ko" href="'+escape(ko_url,quote=True)+'">'
          '<link rel="alternate" hreflang="en" href="'+escape(en_url,quote=True)+'">'
          '<link rel="alternate" hreflang="x-default" href="'+escape(ko_url,quote=True)+'">')
    return html.replace('</head>',tags+'</head>',1)
def render_native(slug,output):
    if slug not in NATIVE:raise ValueError('Not a generated hub-native tool: '+slug)
    src=ROOT/'site-factory/sites'/slug/'public'
    en_url='https://abreda.com/en/tools/'+slug+'/'
    ko_url='https://abreda.com/tools/'+slug+'/'
    output=Path(output)
    output.mkdir(parents=True,exist_ok=True)
    source=(src/'index.html').read_text(encoding='utf-8')
    (output/'index.html').write_text(localize_html(source,slug,ko_url,en_url),encoding='utf-8')
    # Keep original JS behavior identical. UI results are translated by a
    # small scoped view-layer adapter; CSV parsing keys remain untouched.
    for p in src.iterdir():
        if p.is_file() and p.name not in ('index.html',) and p.suffix in ('.js','.css','.png','.svg','.webp','.jpg','.mjs'):
            shutil.copy2(p,output/p.name)
    (output/'runtime-translate.js').write_text(RUNTIME,encoding='utf-8')
    text=(output/'index.html').read_text(encoding='utf-8')
    text=text.replace('</body>','<script defer src="./runtime-translate.js"></script></body>',1)
    (output/'index.html').write_text(text,encoding='utf-8')
    return text
def generate_work(slug,write=True,public_root=None):
    path=(Path(public_root) if public_root is not None else ROOT/'work-sites'/slug/'public')/'index.html'
    if not path.is_file():raise FileNotFoundError(path)
    if slug not in EDITORIAL:raise KeyError(slug)
    root=path.parent
    ko='https://tb-'+slug+'.pages.dev/'
    en=ko+'en/'
    from hub_domains import canonical_pair
    if pair:=canonical_pair(slug):ko,en=pair
    source=path.read_text(encoding='utf-8')
    result=localize_html(source,slug,ko,en,app_path='work')
    # The original scripts are the unchanged calculation engine.
    result=result.replace('</body>','<script defer src="../runtime-translate.js"></script></body>',1)
    if write:
        korean=patch_korean(source,ko,en)
        if '</main>' in korean:korean=korean.replace('</main>',korean_editorial(slug)+'</main>',1)
        else:korean=korean.replace('</body>',korean_editorial(slug)+'</body>',1)
        (root/'index.html').write_text(korean,encoding='utf-8')
        dest=root/'en';dest.mkdir(exist_ok=True)
        (dest/'index.html').write_text(result,encoding='utf-8')
        (root/'runtime-translate.js').write_text(RUNTIME,encoding='utf-8')
        sitemap=root/'sitemap.xml'
        if sitemap.is_file():
            text=sitemap.read_text(encoding='utf-8')
            if en not in text:
                if '</urlset>' not in text:raise ValueError('Invalid sitemap for '+slug)
                text=text.replace('</urlset>','<url><loc>'+escape(en)+'</loc></url>\n</urlset>')
                sitemap.write_text(text,encoding='utf-8')
            from hub_domains import rewrite_links
            sitemap.write_text(rewrite_links(sitemap.read_text()),encoding='utf-8')
        from hub_domains import legacy_routes
        from canonical_redirects import write_alias
        legacy=next((row for row in legacy_routes() if row['source']=='work' and row['slug']==slug),None)
        if legacy:
            write_alias(root,legacy)
    return result
# Translation runs only on known UI strings; no rewriting of user-supplied files.
RUNTIME=r"""(()=>{'use strict';if(document.documentElement.lang!=='en')return;
const phrases=[
['입력 후 실행하세요.','Enter the details and run the tool.'],
['입력한 뒤 실행하세요.','Enter the details and run the tool.'],
['검사 결과가 이곳에 표시됩니다.','Inspection results appear here.'],
['검사 전','Not yet inspected'],['검사하는 중...','Inspecting...'],
['검사 완료','Inspection complete'],['측정 완료','Measurement complete'],
['저장 완료','Saved'],['완료','Complete'],['오류','Error'],['실패','Failed'],
['누락','Missing'],['중복','Duplicate'],['통과','Pass'],
['미확인','Not checked'],['용량 초과','Too large'],
['결과','Results'],['검사 결과','Inspection results'],
['종류','Type'],['항목','Item'],['설명','Details'],['수량','Quantity'],
['금액','Amount'],['파일명','Filename'],['원본 이름','Original filename'],
['새 이름','New filename'],['원본 KB','Original KB'],['출력 KB','Output KB'],
['상태','Status'],['페이지','Page'],['단계','Stage'],
['원판','Source board'],['조각','Pieces'],['품목','Item'],
['단가','Unit price'],['총금액','Total amount'],['총 합계','Grand total'],
['순이익','Net profit'],['손익분기 판매가','Break-even selling price'],
['공급가액','Subtotal before VAT'],['부가세','VAT'],
['날짜','Date'],['이름','Name'],['개수','Count'],['합계','Total'],
['주문','Order'],['메뉴','Menu'],['옵션','Options'],
['검사 중','Checking'],['이름 없음','Untitled'],
['준비','Preparation'],['작업','Work'],['검수','Review'],
['명도 대비','Contrast ratio'],['AA 일반 문자','AA normal text'],
['AA 큰 문자','AA large text'],['AAA 일반 문자','AAA normal text'],
['AAA 큰 문자','AAA large text'],
['미입금 후보','Unpaid invoice candidate'],['금액 불일치','Amount mismatch'],
['복수 입금','Multiple payments'],['청구자료 검토','Review invoice data'],
['입금자료 검토','Review payment data'],
['품목코드','Item code'],['상품코드','Product code'],
['중복 옵션','Duplicate option'],['중복 배정','Assignment overlap'],
['수량 불일치','Quantity mismatch'],['자료 확인','Review source data'],
['코드 또는 수량 없음','Missing code or quantity'],
['한쪽 목록에만 존재','Only found in one file'],
['검사 오류','Inspection error'],['준비 완료','Ready'],
['파일이 아직 없습니다.','No file selected.'],
['파일을 먼저 선택하세요.','Choose a file first.'],
['파일이 필요합니다.','File required.'],
['파일당 최대 16MB','Maximum 16MB per file.'],
['CSV 제목/자료 형식을 확인하세요 (최대 50,000행).','Check the CSV header and rows (maximum 50,000 rows).']
];
const exact=new Map(phrases);
const prefixes=[
[/^명도 대비(?=\s)/,'Contrast ratio'],
[/^순이익률(?=\s)/,'Profit margin'],
[/^대체색(?=\s)/,'Suggested color'],
[/^총금액(?=\s)/,'Total amount'],
[/^반품(?=\s)/,'Return deadline'],
[/^보증(?=\s)/,'Warranty'],
[/^검사 오류:/,'Inspection error:'],
[/^오류:/,'Error:'],
[/^결과:/,'Results:'],
[/^총 합계(?=\s)/,'Grand total'],
[/^원판(?=\s)/,'Source board'],
[/^조각(?=\s)/,'Pieces']
];
let modifying=false;
function translate(node){
 if(!node||node.nodeType!==3||!/[가-힣]/.test(node.textContent))return;
 const el=node.parentElement;
 if(!el||el.closest('script,style,textarea,option,pre,code,.tb-lang-switch,[contenteditable=true]'))return;
 const raw=node.textContent,txt=raw.trim();
 if(exact.has(txt)){node.textContent=raw.replace(txt,exact.get(txt));return}
 // Avoid rewriting user-provided filenames, invoice IDs, and cell values.
 if(el.closest('td,li'))return;
 if(!el.closest('#status,#result,#out,#preview')&& !['th','h2','h3','span','small','p','label'].includes(el.tagName.toLowerCase()))return;
 let next=raw;
 for(const [re,label] of prefixes)next=next.replace(re,label);
 if(next!==raw)node.textContent=next;
}
function scan(root){if(modifying)return;modifying=true;try{const tree=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),nodes=[];while(tree.nextNode())if(tree.currentNode.textContent.length<300)nodes.push(tree.currentNode);nodes.forEach(translate)}finally{modifying=false}}
const observer=new MutationObserver(changes=>{if(modifying)return;for(const c of changes){if(c.type==='characterData')scan(c.target.parentNode);else for(const n of c.addedNodes)if(n.nodeType===1||n.nodeType===3)scan(n.nodeType===3?n.parentNode:n)}});
document.addEventListener('DOMContentLoaded',()=>{scan(document.body);observer.observe(document.body,{childList:true,characterData:true,subtree:true})},{once:true});
})();""";

def generate_work_catalog(directory):
    """One English directory for thirty real, distinct Work tools, not doorway pages."""
    directory=Path(directory)
    directory.mkdir(parents=True,exist_ok=True)
    items=sorted(((slug,data) for slug,data in EDITORIAL.items() if slug not in NATIVE))
    cards=[]
    for slug,(title,summary,how,output,limits) in items:
        from search_titles import name
        title=name(slug,'en',title)
        url='https://tb-'+slug+'.pages.dev/en/'
        cards.append('<article class="entry"><h2>'+escape(title)+'</h2><p>'+escape(summary)+'</p><p class="detail">'+escape(output)+'</p>'
                     '<a href="'+escape(url,quote=True)+'" rel="noopener">Open '+escape(title)+'</a></article>')
    html=('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
          '<meta name="robots" content="index,follow"><title>Specialized File and Workflow Tools | ABREDA</title>'
          '<meta name="description" content="Browse practical browser tools for inventory, invoices, certificates, media file checks, subtitle processing, schedules and more. English instructions and local file processing.">'
          '<link rel="canonical" href="https://abreda.com/en/new-tools/">'
          '<link rel="alternate" hreflang="en" href="https://abreda.com/en/new-tools/">'
          '<link rel="alternate" hreflang="ko" href="https://abreda.com/new-tools/">'
          '<link rel="alternate" hreflang="x-default" href="https://abreda.com/new-tools/">'
          '<style>body{font:16px/1.65 system-ui,sans-serif;max-width:1100px;margin:auto;padding:22px;background:#f6f8fc;color:#22324b}'
          'a{color:#2258c5}header{display:flex;justify-content:space-between;gap:20px}h1{font-size:clamp(28px,5vw,42px)}'
          '.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(270px,1fr));gap:17px}.entry{background:white;border:1px solid #dfe7f2;padding:20px;border-radius:14px}'
          '.entry h2{margin:0;font-size:20px}.entry p{margin:8px 0}.entry .detail{font-size:13px;color:#586d86}</style></head><body>'
          '<header><a href="https://abreda.com/en/">ABREDA</a><a href="https://abreda.com/new-tools/" hreflang="ko">한국어</a></header>'
          '<main><h1>Specialized file and workflow tools</h1>'
          '<p>Use these independent browser tools to organize files, validate document exports and review operational data. '
          'Choose the tool for your particular task. Each page explains accepted inputs, practical steps, available results and limitations.</p>'
          '<div class="grid">'+''.join(cards)+'</div>'
          '<section><h2>Before using a tool</h2><p>Keep the original files and inspect the output, especially before work involving contracts, payments or equipment. '
          'The listed tools do not replace official verification or professional advice. Read each tool page for its exact supported file formats.</p></section></main>'
          '<footer><a href="https://abreda.com/en/privacy">Privacy policy</a> · <a href="https://abreda.com/en/contact">Contact</a></footer></body></html>')
    (directory/'index.html').write_text(html,encoding='utf-8')
    return len(items)

def main():
    p=argparse.ArgumentParser();p.add_argument('--work',help='Work slug or all');p.add_argument('--native');p.add_argument('--output');p.add_argument('--check',action='store_true')
    a=p.parse_args()
    if a.native:
        if not a.output:p.error('--native needs --output')
        render_native(a.native,Path(a.output))
        print('NATIVE_EN_RENDERED',a.native)
    elif a.work:
        slugs=sorted(set(EDITORIAL)-NATIVE) if a.work=='all' else [a.work]
        for slug in slugs:
            result=generate_work(slug,write=not a.check)
            if '<html lang="en"' not in result:raise ValueError('English lang not set '+slug)
            if not re.search(r'<h1[^>]*>',result):raise ValueError('Missing heading '+slug)
            print('WORK_EN_RENDERED',slug,len(result))
    else:p.error('Choose --work or --native')
if __name__=='__main__':main()
