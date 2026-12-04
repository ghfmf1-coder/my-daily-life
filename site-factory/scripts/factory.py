#!/usr/bin/env python3
"""ABREDA site factory: safe site validation and packaging, stdlib only."""
from __future__ import annotations
import json
import os
import re
import shutil
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse
from branding import render_icon, render_ico

ROOT = Path(__file__).resolve().parents[1]
SITES = ROOT / 'sites'
NAME = re.compile(r'^[a-z][a-z0-9-]{1,39}$')
BLOCKED_PARTS = {'.git', '.github', '.env', 'node_modules', '.DS_Store', '__pycache__', 'private', 'secrets'}
BLOCKED_ENDINGS = ('.pem', '.key', '.p12', '.pfx', '.sqlite', '.db', '.bak', '.log')
ALLOWED_EXT = {'.html', '.css', '.js', '.mjs', '.json', '.txt', '.xml', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.gif', '.ico', '.woff', '.woff2', '.webmanifest', '.pdf', '.wasm', '.csv'}

NATIVE_ROOT_TOOLS = ('privacy-redactor','submission-auditor','shift-calendar','worktime-analyzer','label-sheet-maker','cut-plan-optimizer','recurring-payment-finder','meal-timeline','handover-checklist','group-order-summary') + ('image-compress-lab','pdf-page-workshop','bulk-file-renamer','room-layout-planner','quote-document-maker','warranty-deadline-tracker','share-qr-card','seller-profit-math','color-contrast-audit','document-scan-studio')

class SiteError(ValueError):
    pass

class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = False
        self.description = False
        self.viewport = False
        self.local_assets = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'title':
            self.title = True
        if tag == 'meta' and attrs.get('name','').lower() == 'description' and attrs.get('content','').strip():
            self.description = attrs['content'].strip()
        if tag == 'meta' and attrs.get('name','').lower() == 'viewport':
            self.viewport = True
        if tag in ('script', 'img', 'link'):
            key = 'src' if tag in ('script','img') else 'href'
            if (url := attrs.get(key)):
                self.local_assets.append(url)

def validate_name(name: str) -> str:
    if not isinstance(name, str) or not NAME.fullmatch(name) or '--' in name or name.endswith('-'):
        raise SiteError('site/project 이름은 2~40자 소문자 영문·숫자·하이픈이어야 합니다.')
    return name

def read_site(slug: str, require_approval: bool = False) -> tuple[dict, Path]:
    validate_name(slug)
    directory = SITES / slug
    path = directory / 'site.json'
    if not path.is_file() or path.is_symlink():
        raise SiteError(f'{slug}: site.json 없음')
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict):
        raise SiteError(f'{slug}: site.json은 객체여야 합니다.')
    if data.get('slug') != slug:
        raise SiteError(f'{slug}: slug 불일치')
    validate_name(data.get('project',''))
    if not data['project'].startswith('tb-'):
        raise SiteError(f'{slug}: 프로젝트 이름은 tb-로 시작해야 합니다. 기존 프로젝트 보호.')
    if type(data.get('approved')) is not bool:
        raise SiteError(f'{slug}: approved는 true 또는 false여야 합니다.')
    if require_approval and not data['approved']:
        raise SiteError(f'{slug}: 사용자 승인 전이므로 배포 금지 (approved=false)')
    for key in ('title','description'):
        if not isinstance(data.get(key),str) or len(data[key].strip()) < 3:
            raise SiteError(f'{slug}: {key} 필수')
    if 'title_en' in data and (
        not isinstance(data['title_en'],str) or len(data['title_en'].strip())<3
        or re.search(r'[가-힣]',data['title_en'])
    ):
        raise SiteError(f'{slug}: title_en에는 실제 영어 도구 이름을 입력하세요.')
    measurement_id = data.get('ga4_measurement_id')
    if measurement_id is not None and (not isinstance(measurement_id, str) or not re.fullmatch(r'G-[A-Z0-9]{6,20}', measurement_id)):
        raise SiteError(f'{slug}: ga4_measurement_id must be a real G- measurement ID')
    domain = data.get('domain')
    if domain is not None:
        if not isinstance(domain, str) or not re.fullmatch(r'(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}', domain):
            raise SiteError(f'{slug}: domain 값 오류')
    canonical_url = data.get('canonical_url')
    if canonical_url:
        u = urlparse(canonical_url)
        if u.scheme != 'https' or not u.hostname or u.path not in ('','/') or u.query or u.fragment:
            raise SiteError(f'{slug}: canonical_url에는 https 홈페이지 주소만 입력')
        if u.hostname not in (f"{data['project']}.pages.dev", domain):
            raise SiteError(f'{slug}: canonical_url은 배포 주소 또는 확인된 도메인이어야 합니다.')
    from search_titles import name
    data['title']=name(slug,'ko',data['title'])
    return data, directory

def validate_locale_pages(data: dict, public: Path) -> list[str]:
    """Require real, discoverable English interfaces for multilingual public tools.

    Never fabricate localized pages by duplicating Korean content for search bots.
    Explicitly declared locales are a publishing contract, not SEO keywords.
    """
    locales = data.get('locales')
    if locales is None:
        return []
    if locales != ['ko', 'en']:
        raise SiteError('현재 다국어 공개 도구는 locales=["ko","en"]을 사용해야 합니다.')
    for language, rel in (('ko', 'index.html'), ('en', 'en/index.html')):
        path = public / rel
        if language == 'en' and data.get('generated_en') is True:
            if data['slug'] not in NATIVE_ROOT_TOOLS:
                raise SiteError('English auto-rendering is restricted to curated hub-native tools')
            from bilingual_en import EDITORIAL, localize_html
            slug=data['slug']
            if slug not in EDITORIAL:raise SiteError('Missing reviewed English copy for '+slug)
            text=localize_html((public/'index.html').read_text(encoding='utf-8'),slug,
                               'https://abreda.com/tools/'+slug+'/',
                               'https://abreda.com/en/tools/'+slug+'/')
        else:
            if not path.is_file():
                raise SiteError(f'{data["slug"]}: {language} 실제 번역 페이지가 필요합니다: {rel}')
            text = path.read_text(encoding='utf-8')
        if 'FACTORY_STARTER_DO_NOT_PUBLISH' in text:
            if data['approved']:
                raise SiteError(f'{data["slug"]}: {language} 미완성 번역 페이지 공개 금지')
        if f'lang="{language}"' not in text:
            raise SiteError(f'{data["slug"]}: {rel}의 html lang 속성이 잘못되었습니다.')
        if language == 'en' and data['approved']:
            stripped = re.sub(r'<[^>]+>', ' ', re.sub(r'<style[^>]*>.*?</style>', ' ', text, flags=re.I | re.S))
            english_words = re.findall(r'\b[A-Za-z]{3,}\b', stripped)
            if len(english_words) < 65 or '<h1' not in text.lower():
                raise SiteError(f'{data["slug"]}: 영어 이용자에게 제공할 충분한 실제 UI·설명이 필요합니다.')
    return locales

def validate_site(slug: str, require_approval: bool = False) -> dict:
    data, site = read_site(slug, require_approval)
    if data['approved'] and data.get('deploy_mode')=='hub_only' and data.get('title_en'):
        manifest=json.loads((ROOT/'ops'/'visit-sites.json').read_text(encoding='utf-8'))
        entries=[row for row in manifest['sites'] if row.get('siteId')==data['project']]
        if len(entries)!=1 or entries[0].get('url')!='https://abreda.com/tools/'+slug+'/':
            raise SiteError(f'{slug}: register the canonical visit source in ops/visit-sites.json')
    if data.get('blog_required') and data.get('approved'):
        blog_file=site/'blog.json'
        if not blog_file.is_file() or blog_file.is_symlink():
            raise SiteError(f'{slug}: blog.json is required before publishing a new tool')
        blog=json.loads(blog_file.read_text(encoding='utf-8'))
        if blog.get('status')!='reviewed' or blog.get('tool')!=slug:
            raise SiteError(f'{slug}: publication requires a reviewed, tool-specific blog.json')
        from blog_articles import check_language, URL
        if not isinstance(blog.get('slug'),str) or not URL.fullmatch(blog['slug']) or not blog.get('published'):
            raise SiteError(f'{slug}: article slug and publication date are required')
        for language in ('ko','en'):
            check_language(language,blog.get(language))
    public = site / 'public'
    if not public.is_dir() or public.is_symlink():
        raise SiteError(f'{slug}: public 폴더가 필요합니다.')
    index = public / 'index.html'
    if not index.is_file() or index.is_symlink():
        raise SiteError(f'{slug}: public/index.html 없음')
    validate_locale_pages(data, public)
    if data['approved'] and 'FACTORY_STARTER_DO_NOT_PUBLISH' in index.read_text(encoding='utf-8'):
        raise SiteError(f'{slug}: 빈 템플릿은 공개할 수 없습니다.')
    files = 0
    for p in public.rglob('*'):
        if p.is_symlink():
            raise SiteError(f'{slug}: 심볼릭 링크 금지: {p}')
        if not p.is_file():
            continue
        files += 1
        rel = p.relative_to(public)
        if any(part in BLOCKED_PARTS or part.startswith('.') for part in rel.parts):
            raise SiteError(f'{slug}: 비공개 파일 금지: {rel}')
        if p.suffix.lower() not in ALLOWED_EXT or p.name.lower().endswith(BLOCKED_ENDINGS):
            raise SiteError(f'{slug}: 허용되지 않은 파일: {rel}')
        if p.stat().st_size > 25 * 1024 * 1024:
            raise SiteError(f'{slug}: 파일 크기 제한 초과: {rel}')
        if p.suffix == '.html':
            parser = PageParser()
            text = p.read_text(encoding='utf-8')
            parser.feed(text)
            if not (parser.title and parser.viewport and parser.description):
                raise SiteError(f'{slug}: {rel}: title/viewport/description 필수')
            for url in parser.local_assets:
                u = urlparse(url)
                if u.scheme in ('http','https','data') or url.startswith('//') or url.startswith('#'):
                    continue
                if u.scheme or url.startswith('javascript:'):
                    raise SiteError(f'{slug}: 위험한 에셋 URL: {url}')
                if not u.path:
                    continue
                asset = public / u.path.lstrip('/') if u.path.startswith('/') else p.parent / u.path
                resolved = asset.resolve()
                if not resolved.is_relative_to(public.resolve()) or not resolved.is_file():
                    raise SiteError(f'{slug}: 없는 내부 에셋: {rel}: {url}')
    if files > 20000:
        raise SiteError(f'{slug}: 파일 개수 제한 초과')
    return data

def site_list() -> list[str]:
    if not SITES.exists():
        return []
    return sorted(d.name for d in SITES.iterdir() if d.is_dir() and (d / 'site.json').is_file())

def prepare(slug: str, out: Path) -> tuple[dict, str]:
    data = validate_site(slug, require_approval=True)
    src = SITES / slug / 'public'
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(src, out)
    if slug in NATIVE_ROOT_TOOLS and data.get('generated_en') is True:
        from bilingual_en import render_native
        render_native(slug,out/'en')
    if slug == 'toolbox-admin':
        # Publish only non-secret API inventory metadata inside authenticated admin app.
        registry = ROOT / 'api-registry' / 'providers.json'
        from importlib.util import spec_from_file_location, module_from_spec
        spec = spec_from_file_location('api_registry_validation', ROOT / 'api-registry' / 'validate.py')
        module = module_from_spec(spec)
        spec.loader.exec_module(module)
        module.validate(registry)
        shutil.copy2(registry, out / 'api-providers.json')
    canonical = (data.get('canonical_url') or f"https://{data['project']}.pages.dev").rstrip('/')
    # AUTO_HUB_CATALOG: genuine human-useful navigation, server-rendered for
    # people and crawlers; no thin keyword pages, hidden content or fake links.
    if slug == 'toolbox-hub':
        from marketing import build_packets
        from hub_domains import canonical_pair
        items=build_packets()['sites']
        category_map={'my-daily-life':'routine','csv-merge-studio':'data',
                      'novel-planner':'writing','manuscript-lens':'writing','subtitle-sync-studio':'data'}
        def cards(language: str) -> str:
            blocks=[]
            titles={}
            for site in items:
                # A retired legacy app can still exist in marketing and historical records.
                if site['slug'] in {'toolbox-hub', 'my-daily-life'}:
                    continue
                # Keep language-specific catalogues separate; never show untranslated tools.
                if language not in site.get('langs',[]):
                    continue
                info=site.get('copy',{}).get(language,{})
                localized_titles={
                    'csv-column-extractor':{'ko':'CSV 열 선택 추출기','en':'CSV Column Extractor'},
                    'csv-empty-row-remover':{'ko':'CSV 빈 행 제거기','en':'CSV Empty Row Remover'},
                    'jsonl-validator':{'ko':'JSONL 파일 오류 검사기','en':'JSONL File Validator'},
                    'srt-sdh-cleaner':{'ko':'SRT 자막 효과음·화자 표시 제거기','en':'SRT SDH Cleaner'},
                    'vtt-cleaner':{'ko':'VTT 자막 정리기','en':'VTT Subtitle Cleaner'},
                }
                from bilingual_en import EDITORIAL
                local_entry=EDITORIAL.get(site['slug']) if site['slug'] in NATIVE_ROOT_TOOLS else None
                name=(local_entry[0] if language=='en' and local_entry else None) or localized_titles.get(site['slug'],{}).get(language) or info.get('title') or site['title']
                from search_titles import name as search_name
                name=search_name(site['slug'],language,site.get('title_en') if language=='en' and site.get('title_en') else name)
                # No raw slug or generic English title may leak into the Korean catalogue.
                if language=='ko' and not re.search(r'[가-힣]',name):
                    continue
                if language=='en' and re.search(r'[가-힣]',name):
                    continue
                intro=(local_entry[1] if language=='en' and local_entry else None) or info.get('copy') or (site['description'] if language=='ko' else '')
                if language=='en' and not (site.get('title_en') or info.get('title') or site['slug'] in localized_titles or local_entry):
                    continue  # Only allow explicitly translated English titles
                title_key=' '.join(name.split()).casefold()
                prior=titles.get(title_key)
                if prior and (prior.get('title_en') or site.get('title_en')):
                    raise SiteError(f"{language}: duplicate tool title for {prior['slug']} and {site['slug']}")
                titles[title_key]=site
                category=category_map.get(site['slug'],'other')
                slug=site['slug'].lower()
                if any(word in slug for word in ('csv','tsv','json','jsonl','table','column','row','data')):
                    category='data'
                elif any(word in slug for word in ('novel','manuscript','markdown','writing')):
                    category='writing'
                elif any(word in slug for word in ('subtitle','srt','vtt')):
                    category='data'
                elif any(word in slug for word in ('daily','habit','routine')):
                    category='routine'
                cat_label={
                    'ko':{'routine':'일상·루틴','data':'데이터·파일','writing':'웹소설·글쓰기','other':'기타 도구'},
                    'en':{'routine':'Daily life','data':'Data & files','writing':'Writing','other':'Other tools'},
                }[language][category]
                pair=canonical_pair(site['slug'])
                if site['slug'] in {'csv-column-extractor','csv-empty-row-remover','jsonl-validator','srt-sdh-cleaner','vtt-cleaner'} or site['slug'] in NATIVE_ROOT_TOOLS:
                    target='https://abreda.com/'+('en/' if language=='en' else '')+'tools/'+site['slug']+'/'
                elif pair and site.get('title_en'):
                    target=pair[0 if language=='ko' else 1]
                else:
                    target=site['url'].rstrip('/')+'/' if language=='ko' else site['url'].rstrip('/')+'/en/'
                label='바로 사용하기 ↗' if language=='ko' else 'Open tool ↗'
                # Each card has its own meaningful, lightweight SVG illustration.
                # The descriptions remain in data-search and on the destination page,
                # but are deliberately not displayed in the visual catalogue.
                # Each tool gets its own illustration: subject-specific, no shared generic icon.
                artwork={
                  'business-days-calculator':('<rect x="20" y="24" width="120" height="76" rx="6" fill="#fff" stroke="#285ec5" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">CAL</text>'),
                  'appliance-energy-calculator':('<rect x="21" y="24" width="118" height="76" rx="7" fill="#fff" stroke="#c56a28" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">kWh</text>'),
                  'text-to-columns-converter':('<rect x="22" y="24" width="116" height="76" rx="8" fill="#fff" stroke="#198065" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">A|B</text>'),
                  'pdf-compressor':('<rect x="23" y="24" width="114" height="76" rx="9" fill="#fff" stroke="#a84442" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">PDF</text>'),
                  'dimensional-weight-calculator':('<rect x="24" y="24" width="112" height="76" rx="10" fill="#fff" stroke="#7954ac" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">cm³</text>'),
                  'recipe-serving-calculator':('<rect x="25" y="24" width="110" height="76" rx="11" fill="#fff" stroke="#b08b35" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">1→5</text>'),
                  'file-transfer-time-calculator':('<rect x="26" y="24" width="108" height="76" rx="12" fill="#fff" stroke="#257f9d" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">Mbps</text>'),
                  'fuel-cost-calculator':('<rect x="27" y="24" width="106" height="76" rx="13" fill="#fff" stroke="#4c6477" stroke-width="3"/><text x="80" y="72" text-anchor="middle" font-size="23" font-weight="bold" fill="#253e59">km/L</text>'),
                  'unit-price-calculator':('<rect x="24" y="20" width="112" height="84" rx="10" fill="#fff" stroke="#198065" stroke-width="3"/><text x="80" y="55" text-anchor="middle" font-size="22" font-weight="bold" fill="#198065">100g</text><path d="M40 68h80" stroke="#198065" stroke-width="3"/><text x="80" y="91" text-anchor="middle" font-size="16" fill="#123">UNIT</text>'),
                  'discount-coupon-calculator':('<path d="M22 38h116v16a10 10 0 0 0 0 20v16H22V74a10 10 0 0 0 0-20z" fill="#fff3e4" stroke="#b56b1a" stroke-width="3"/><text x="80" y="75" text-anchor="middle" font-size="35" font-weight="bold" fill="#b56b1a">%</text>'),
                  'secure-password-maker':('<rect x="24" y="19" width="112" height="88" rx="7" fill="#f1f6ff" stroke="#2563eb" stroke-width="3"/><circle cx="38" cy="32" r="5" fill="#2563eb"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#2563eb">🔐</text>'),
                  'unix-time-converter':('<rect x="24" y="19" width="112" height="88" rx="8" fill="#f1f6ff" stroke="#047857" stroke-width="3"/><circle cx="45" cy="32" r="5" fill="#047857"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#047857">🕒</text>'),
                  'text-case-converter':('<rect x="24" y="19" width="112" height="88" rx="9" fill="#f1f6ff" stroke="#7c3aed" stroke-width="3"/><circle cx="52" cy="32" r="5" fill="#7c3aed"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#7c3aed">Aa</text>'),
                  'line-sort-deduplicate':('<rect x="24" y="19" width="112" height="88" rx="10" fill="#f1f6ff" stroke="#b45309" stroke-width="3"/><circle cx="59" cy="32" r="5" fill="#b45309"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#b45309">⇅</text>'),
                  'json-pretty-validator':('<rect x="24" y="19" width="112" height="88" rx="11" fill="#f1f6ff" stroke="#0f766e" stroke-width="3"/><circle cx="66" cy="32" r="5" fill="#0f766e"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#0f766e">{}</text>'),
                  'url-component-codec':('<rect x="24" y="19" width="112" height="88" rx="12" fill="#f1f6ff" stroke="#9d174d" stroke-width="3"/><circle cx="73" cy="32" r="5" fill="#9d174d"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#9d174d">%</text>'),
                  'base64-text-codec':('<rect x="24" y="19" width="112" height="88" rx="13" fill="#f1f6ff" stroke="#1d4ed8" stroke-width="3"/><circle cx="80" cy="32" r="5" fill="#1d4ed8"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#1d4ed8">64</text>'),
                  'word-character-counter':('<rect x="24" y="19" width="112" height="88" rx="14" fill="#f1f6ff" stroke="#6d28d9" stroke-width="3"/><circle cx="87" cy="32" r="5" fill="#6d28d9"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#6d28d9">123</text>'),
                  'text-diff-checker':('<rect x="24" y="19" width="112" height="88" rx="15" fill="#f1f6ff" stroke="#be123c" stroke-width="3"/><circle cx="94" cy="32" r="5" fill="#be123c"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#be123c">≠</text>'),
                  'markdown-preview-lite':('<rect x="24" y="19" width="112" height="88" rx="16" fill="#f1f6ff" stroke="#0369a1" stroke-width="3"/><circle cx="101" cy="32" r="5" fill="#0369a1"/><text x="80" y="76" text-anchor="middle" font-size="30" font-weight="800" fill="#0369a1">Md</text>'),
                  'image-compress-lab':('<rect x="25" y="23" width="106" height="83" rx="6" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 44h71M41 67h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="93" cy="76" r="11" fill="#61c8b0"/>'),
                  'pdf-page-workshop':('<rect x="26" y="23" width="106" height="83" rx="7" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 45h71M41 68h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="94" cy="75" r="12" fill="#efad5e"/>'),
                  'bulk-file-renamer':('<rect x="27" y="23" width="106" height="83" rx="8" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 46h71M41 69h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="95" cy="74" r="13" fill="#779de1"/>'),
                  'room-layout-planner':('<rect x="28" y="23" width="106" height="83" rx="9" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 47h71M41 70h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="96" cy="73" r="14" fill="#61c8b0"/>'),
                  'quote-document-maker':('<rect x="29" y="23" width="106" height="83" rx="6" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 48h71M41 71h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="97" cy="72" r="11" fill="#efad5e"/>'),
                  'warranty-deadline-tracker':('<rect x="30" y="23" width="106" height="83" rx="7" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 49h71M41 72h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="98" cy="71" r="12" fill="#779de1"/>'),
                  'share-qr-card':('<rect x="31" y="23" width="106" height="83" rx="8" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 50h71M41 73h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="99" cy="70" r="13" fill="#61c8b0"/>'),
                  'seller-profit-math':('<rect x="25" y="23" width="106" height="83" rx="9" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 51h71M41 74h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="100" cy="69" r="14" fill="#efad5e"/>'),
                  'color-contrast-audit':('<rect x="26" y="23" width="106" height="83" rx="6" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 52h71M41 75h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="101" cy="68" r="11" fill="#779de1"/>'),
                  'document-scan-studio':('<rect x="27" y="23" width="106" height="83" rx="7" fill="#e0edff" stroke="#4678ac" stroke-width="4"/><path d="M41 44h71M41 67h71M54 35v59" stroke="#7aa1cc" stroke-width="4"/><circle cx="102" cy="76" r="12" fill="#61c8b0"/>'),
                  'privacy-redactor':('<rect x="28" y="20" width="104" height="85" rx="9" fill="#e2eefb" stroke="#4677b4" stroke-width="4"/><rect x="40" y="41" width="77" height="15" fill="#1b283e"/><path d="M41 72h62M41 85h45" stroke="#7197c6" stroke-width="5"/>'),
                  'submission-auditor':('<path d="M42 13h64l20 20v77H42z" fill="#fff" stroke="#5371ad" stroke-width="4"/><path d="M106 13v20h20M54 53h15m13 0h27M54 74h15m13 0h27" stroke="#6c93c8" stroke-width="4"/><path d="m54 51 7 7 11-15m-18 29 7 7 11-15" stroke="#2eaf82" stroke-width="4" fill="none"/>'),
                  'shift-calendar':('<rect x="27" y="27" width="106" height="83" rx="8" fill="#fff" stroke="#6c81b3" stroke-width="4"/><path d="M27 48h106M48 20v15M110 20v15M58 64h14M84 64h14M58 85h14M84 85h14" stroke="#779ac6" stroke-width="6"/><circle cx="114" cy="91" r="11" fill="#e9ad55"/>'),
                  'worktime-analyzer':('<circle cx="80" cy="68" r="42" fill="#fff" stroke="#517baf" stroke-width="6"/><path d="M80 43v26l20 12" stroke="#284e82" stroke-width="6" fill="none"/><path d="M61 15h38M80 15v10" stroke="#d9954b" stroke-width="7"/><circle cx="80" cy="68" r="5" fill="#d9954b"/>'),
                  'label-sheet-maker':('<rect x="30" y="16" width="100" height="96" rx="4" fill="#fff" stroke="#5f85ba" stroke-width="4"/><rect x="41" y="29" width="36" height="24" fill="#d9eefc" stroke="#619ac1"/><rect x="84" y="29" width="36" height="24" fill="#f3e0ba" stroke="#bb955e"/><rect x="41" y="60" width="36" height="24" fill="#f3e0ba" stroke="#bb955e"/><rect x="84" y="60" width="36" height="24" fill="#d9eefc" stroke="#619ac1"/>'),
                  'cut-plan-optimizer':('<rect x="25" y="23" width="112" height="86" fill="#e7d8bd" stroke="#936b40" stroke-width="4"/><path d="M25 62h112M82 23v86M25 90h57" stroke="#fff" stroke-width="5"/><path d="m99 40 10 11 18-25" fill="none" stroke="#4788b6" stroke-width="5"/>'),
                  'recurring-payment-finder':('<rect x="37" y="24" width="86" height="75" rx="8" fill="#fff" stroke="#6284ba" stroke-width="4"/><path d="M51 42h59M51 58h46M51 74h36" stroke="#91adce" stroke-width="5"/><path d="m110 94 13 4-4-14M49 101l-12-4 4-13" fill="none" stroke="#31ab91" stroke-width="5"/>'),
                  'meal-timeline':('<path d="M36 48h90v48q-45 22-90 0z" fill="#e5edf8" stroke="#5678ad" stroke-width="4"/><path d="M27 49h107M58 32q-12-10 0-19M81 32q-12-10 0-19M104 32q-12-10 0-19" stroke="#ea9659" stroke-width="5" fill="none"/><circle cx="119" cy="95" r="15" fill="#fff" stroke="#4792b5" stroke-width="4"/>'),
                  'handover-checklist':('<rect x="35" y="24" width="90" height="86" rx="6" fill="#fff" stroke="#6e80ac" stroke-width="4"/><rect x="58" y="17" width="44" height="16" rx="4" fill="#c7dcf5"/><path d="m47 56 7 7 13-16m-20 33 7 7 13-16M74 58h38M74 82h38" stroke="#35ac90" stroke-width="5" fill="none"/>'),
                  'group-order-summary':('<rect x="21" y="31" width="72" height="71" rx="7" fill="#fff" stroke="#6789b5" stroke-width="4"/><rect x="67" y="17" width="72" height="71" rx="7" fill="#f6fbff" stroke="#6789b5" stroke-width="4"/><path d="M78 37h48M78 52h38M78 66h43M32 79h26" stroke="#87a5ca" stroke-width="5"/>'),
                  'manuscript-lens':('<path d="M37 18h65l21 22v66H37z" fill="#fff" stroke="#536ea5" stroke-width="3"/><path d="M102 18v22h21M49 54h60M49 67h42M49 80h34" fill="none" stroke="#9bb0d3" stroke-width="3"/><path d="m91 87 9 10 19-23" fill="none" stroke="#d38b3d" stroke-width="6"/>'),
                  'camera-lens-check':('<circle cx="80" cy="62" r="43" fill="#25374d" stroke="#6384a6" stroke-width="5"/><circle cx="80" cy="62" r="29" fill="#466f91" stroke="#d0e2ef" stroke-width="4"/><path d="M64 37 95 85M53 68l54-15M66 86l26-49" stroke="#94c8dd" stroke-width="5"/><circle cx="80" cy="62" r="11" fill="#172e47"/><path d="m114 94 16 16" stroke="#dba35a" stroke-width="8" stroke-linecap="round"/>'),
                  'card-grading-lab':('<rect x="39" y="13" width="82" height="102" rx="8" fill="#fff" stroke="#8b72bb" stroke-width="4"/><rect x="48" y="23" width="64" height="18" rx="3" fill="#dc5a63"/><text x="60" y="36" font-size="13" font-weight="bold" fill="#fff">PSA</text><path d="m80 47 23 14-9 30H66l-9-30z" fill="#d8b8f0" stroke="#8b72bb" stroke-width="3"/><path d="m80 52 6 14 14 1-11 9 3 13-12-7-12 7 3-13-11-9 14-1z" fill="#f0b949"/>'),
                  'comic-condition-lab':('<path d="M30 24h92v82H30z" fill="#fff" stroke="#4f8a9d" stroke-width="4"/><path d="M39 33h35v32H39zM81 33h32v32H81zM39 71h74v26H39z" fill="#a9e0e6" stroke="#3d899d" stroke-width="2"/><path d="m47 55 10-12 8 8m24 6 8-14 9 8" fill="none" stroke="#28667c" stroke-width="3"/><path d="m117 92 12 13" stroke="#e59a49" stroke-width="7"/><circle cx="110" cy="84" r="15" fill="none" stroke="#e59a49" stroke-width="5"/>'),
                  'aquarium-water-lab':('<path d="M24 42h112v57H24z" fill="#b8e9ef" stroke="#3c94ad" stroke-width="4"/><path d="M24 59q30-15 56 0t56 0" fill="none" stroke="#fff" stroke-width="4"/><path d="m49 77 13-8 13 8-13 8z" fill="#ed9860"/><circle cx="105" cy="77" r="10" fill="#5eadd3"/>'),
                  'gem-photo-inspection':('<path d="M42 47 63 25h34l21 22-38 55z" fill="#b8e5f4" stroke="#477da7" stroke-width="4"/><path d="M42 47h76M63 25l-5 22 22 55 22-55-5-22" fill="none" stroke="#477da7" stroke-width="3"/><circle cx="120" cy="94" r="15" fill="none" stroke="#d39c53" stroke-width="5"/>'),
                  'keyboard-switch-diagnostics':('<rect x="20" y="37" width="120" height="65" rx="10" fill="#e4e8f3" stroke="#596b98" stroke-width="4"/><path d="M34 53h18v15H34zM61 53h18v15H61zM88 53h18v15H88zM115 53h12v15h-12zM36 78h87v12H36z" fill="#fff" stroke="#8b99b5" stroke-width="2"/><path d="m77 21 9 11 10-11" fill="none" stroke="#e39d45" stroke-width="5"/>'),
                  'sneaker-condition-lab':('<path d="M23 83q22 1 37-31l16 17 22 7 35 6q11 3 10 18H23z" fill="#fff" stroke="#6488ba" stroke-width="4"/><path d="m62 66 20 6m-15-13 20 6M23 94h120" stroke="#db8b62" stroke-width="4"/><path d="M100 77v-13" stroke="#6488ba" stroke-width="3"/>'),
                  'stl-print-check':('<path d="m80 17 45 26v51l-45 26-45-26V43z" fill="#dce7f6" stroke="#587eae" stroke-width="4"/><path d="m35 43 45 26 45-26M80 69v51" fill="none" stroke="#587eae" stroke-width="4"/><path d="m63 45 18-11 18 11-18 11z" fill="#e3a956"/>'),
                  'used-car-inspection':('<path d="m28 80 14-29q4-8 14-8h47q11 0 15 8l14 29 8 4v20H20V84z" fill="#b8d3f3" stroke="#537eb2" stroke-width="4"/><path d="m48 56-9 22h82l-10-22z" fill="#fff"/><circle cx="46" cy="103" r="10" fill="#263c55"/><circle cx="114" cy="103" r="10" fill="#263c55"/>'),
                  'vinyl-condition-lab':('<circle cx="80" cy="66" r="47" fill="#27354c" stroke="#61788f" stroke-width="4"/><circle cx="80" cy="66" r="33" fill="none" stroke="#60718c" stroke-width="2"/><circle cx="80" cy="66" r="20" fill="#e1ad67"/><circle cx="80" cy="66" r="5" fill="#fff"/><path d="m111 27 22 10-15 25" fill="none" stroke="#b7b9c6" stroke-width="5"/>'),
                  'watch-inspection-lab':('<path d="M62 9h36l-6 29H68zM68 96h24l6 22H62z" fill="#cfb8a0" stroke="#907b68" stroke-width="3"/><circle cx="80" cy="67" r="36" fill="#fff" stroke="#637d9d" stroke-width="6"/><path d="M80 42v25l17 10" stroke="#324e72" stroke-width="5" fill="none"/><circle cx="80" cy="67" r="4" fill="#324e72"/>'),
                  'deployment-check':('<rect x="30" y="28" width="100" height="75" rx="9" fill="#213b5b"/><path d="M43 49h74M43 64h50M43 79h32" stroke="#a6d5ee" stroke-width="4"/><path d="m97 83 9 9 18-20" fill="none" stroke="#43c99a" stroke-width="6"/>'),
                  'toolbox-admin':('<rect x="28" y="28" width="104" height="75" rx="8" fill="#fff" stroke="#517eb4" stroke-width="4"/><path d="M28 48h104M65 48v55" stroke="#517eb4" stroke-width="3"/><path d="m78 88 14-21 10 8 16-18" stroke="#2da68b" stroke-width="5" fill="none"/>'),
                  'my-daily-life':('<rect x="30" y="22" width="100" height="82" rx="12" fill="#fff" stroke="#5d91d9" stroke-width="3"/><path d="M30 43h100" stroke="#5d91d9" stroke-width="3"/><path d="M53 22v14m54-14v14" stroke="#275eb7" stroke-width="5"/><path d="m46 62 8 8 14-18m8 12 7 7 14-18" fill="none" stroke="#19ad83" stroke-width="5" stroke-linecap="round"/><circle cx="110" cy="84" r="10" fill="#ffe3a2"/>'),
                  'csv-column-extractor':('<rect x="22" y="23" width="116" height="80" rx="8" fill="#fff" stroke="#5385ca" stroke-width="3"/><path d="M22 44h116M60 23v80M99 23v80M22 65h116M22 84h116" stroke="#a3bfe9" stroke-width="2"/><rect x="61" y="45" width="37" height="57" fill="#ffdc78" opacity=".9"/><path d="m82 80 12 14 4-9 11-3z" fill="#2d69e0" stroke="#fff" stroke-width="2"/>'),
                  'csv-empty-row-remover':('<rect x="18" y="22" width="85" height="81" rx="8" fill="#fff" stroke="#4eae94" stroke-width="3"/><path d="M18 43h85M18 65h85M50 22v81" stroke="#9ad4c2" stroke-width="3"/><path d="M65 54h21" stroke="#ef7676" stroke-width="5"/><path d="m111 48 15 16-15 16" stroke="#1db98a" stroke-width="5" fill="none"/><rect x="124" y="41" width="23" height="44" rx="5" fill="#ddf8ef" stroke="#39ad89" stroke-width="2"/>'),
                  'csv-merge-studio':('<rect x="12" y="31" width="62" height="70" rx="7" fill="#fff" stroke="#68a4d8" stroke-width="3"/><rect x="86" y="22" width="62" height="70" rx="7" fill="#fff" stroke="#68a4d8" stroke-width="3"/><path d="M21 50h44M21 64h44M95 42h44M95 56h44" stroke="#a4c3e8" stroke-width="4"/><path d="M65 78h30m-8-8 8 8-8 8" stroke="#f2a43a" stroke-width="5" fill="none"/>'),
                  'jsonl-validator':('<rect x="33" y="19" width="94" height="90" rx="9" fill="#19283d"/><path d="M47 37h36M47 51h62M47 65h53M47 79h30" stroke="#7fc6b9" stroke-width="4" stroke-linecap="round"/><circle cx="113" cy="87" r="17" fill="#e95466"/><path d="M113 77v13m0 7v1" stroke="#fff" stroke-width="4" stroke-linecap="round"/>'),
                  'manuscript-lens':('<path d="M25 34q27-10 55 6v63q-28-16-55-7zm55 6q28-16 55-6v62q-27-9-55 7z" fill="#fff5e6" stroke="#b88954" stroke-width="3"/><path d="M38 52h28M38 64h25M93 52h26M93 64h23" stroke="#d5b18a" stroke-width="3"/><circle cx="105" cy="76" r="18" fill="#e0f6ff" fill-opacity=".85" stroke="#398ac2" stroke-width="5"/><path d="m118 89 15 15" stroke="#398ac2" stroke-width="6"/>'),
                  'novel-planner':('<rect x="20" y="20" width="120" height="86" rx="9" fill="#fff" stroke="#9777d5" stroke-width="3"/><path d="M34 43h92M34 65h92M34 87h92" stroke="#ded1f6" stroke-width="3"/><circle cx="48" cy="43" r="7" fill="#8c72d7"/><circle cx="93" cy="65" r="7" fill="#edab4f"/><circle cx="117" cy="87" r="7" fill="#39b7a0"/><path d="m55 44 32 18 23 21" stroke="#9473c6" stroke-width="3" fill="none"/>'),
                  'srt-sdh-cleaner':('<path d="M35 18h68l20 20v66H35z" fill="#fff" stroke="#557fb8" stroke-width="3"/><path d="M103 18v20h20" fill="none" stroke="#557fb8" stroke-width="3"/><text x="46" y="58" font-size="20" font-weight="bold" fill="#284f91">SRT</text><path d="M48 72h55M48 83h35" stroke="#a1b7d8" stroke-width="4"/><path d="m111 79 11 10 17-22" fill="none" stroke="#29b89b" stroke-width="6"/>'),
                  'subtitle-sync-studio':('<rect x="19" y="27" width="122" height="73" rx="9" fill="#203d67"/><path d="m62 47 24 16-24 16z" fill="#fff"/><path d="M35 89h91" stroke="#92b1e6" stroke-width="3"/><circle cx="85" cy="89" r="6" fill="#f3c264"/><path d="M38 17v15M52 17v15M66 17v15" stroke="#e2a95b" stroke-width="3"/>'),
                  'vtt-cleaner':('<path d="M30 22h100v81H30z" rx="7" fill="#fff" stroke="#9277c8" stroke-width="3"/><rect x="42" y="35" width="76" height="25" rx="6" fill="#6246b9"/><text x="57" y="54" font-size="17" font-weight="bold" fill="#fff">VTT</text><path d="M46 75h67M46 88h43" stroke="#b6a3dc" stroke-width="4"/><path d="m112 88 9 8 13-17" stroke="#32bdad" stroke-width="5" fill="none"/>'),
                }
                if site.get('title_en') and slug not in artwork:
                    motif=''
                elif slug in artwork:
                    motif=artwork[slug]
                elif 'csv' in slug:
                    motif='<rect x="22" y="23" width="116" height="82" rx="10" fill="#fff" stroke="#76a7c7" stroke-width="3"/><path d="M22 45h116M22 67h116M60 23v82M99 23v82" stroke="#b3d3e8" stroke-width="3"/><circle cx="118" cy="83" r="13" fill="#e4a849"/>'
                elif 'subtitle' in slug or 'srt' in slug or 'vtt' in slug:
                    motif='<rect x="21" y="27" width="118" height="70" rx="10" fill="#203c6b"/><path d="m66 47 26 16-26 16z" fill="#fff"/><path d="M37 88h87" stroke="#91b4ec" stroke-width="4"/>'
                elif 'novel' in slug or 'manuscript' in slug:
                    motif='<path d="M24 30q26-9 56 9v62q-30-18-56-9zm56 9q30-18 56-9v62q-26-9-56 9z" fill="#fff2dc" stroke="#b48b5a" stroke-width="3"/>'
                else:
                    # Never silently reuse a generic checkmark for unrelated tools.
                    # An unillustrated site is a build error until unique artwork exists.
                    raise SiteError('toolbox-hub: missing unique card artwork for '+slug)
                visual='<div class="tool-art" aria-hidden="true"><svg viewBox="0 0 160 124" role="presentation" focusable="false" xmlns="http://www.w3.org/2000/svg">'+motif+'</svg></div>' if motif else ''
                blocks.append(
                    '<article class="tool" data-category="'+escape(category,quote=True)+'" data-search="'+
                    escape(' '.join((name,site['title'],site['description'],intro,site['slug'])),quote=True)+'">'+
                    '<span class="tag">'+escape(cat_label)+'</span>'+visual+
                    '<h3>'+escape(name)+'</h3><div class="actions"><a href="'+escape(target,quote=True)+'" rel="noopener noreferrer">'+
                    label+'</a></div></article>'
                )
            return '\n'.join(blocks)
        for language, relative in (('ko','index.html'),('en','en/index.html')):
            path=out/relative
            source=path.read_text(encoding='utf-8')
            if '<!-- AUTO_CATALOG_CARDS -->' not in source:
                raise SiteError('toolbox-hub: missing catalog placeholder in '+relative)
            path.write_text(source.replace('<!-- AUTO_CATALOG_CARDS -->',cards(language)),encoding='utf-8')
    # NEW_WORK_DIRECTORY: replace generic directory cards with each actual tool's
    # distinct input and capability description. One useful navigation page,
    # never a large collection of keyword/doorway pages.
    if slug == 'toolbox-hub':
        directory = out / 'new-tools' / 'index.html'
        if directory.is_file():
            source = directory.read_text(encoding='utf-8')
            seen = set()
            def render_real_work_card(match):
                original = match.group(0)
                m = re.search(r'href="https://tb-([a-z0-9-]+)[.]pages[.]dev/"', original)
                if not m:
                    return original
                site = m.group(1)
                site_source = ROOT.parent / 'work-sites' / site / 'public' / 'index.html'
                if not site_source.is_file():
                    raise SiteError('Directory link has no source: ' + site)
                html = site_source.read_text(encoding='utf-8')
                heading = re.search(r'<title>([^<]+)</title>', html, flags=re.I)
                description = re.search(r'<meta name="description" content="([^"]+)"', html, flags=re.I)
                if not heading or not description:
                    raise SiteError('Directory metadata missing: ' + site)
                import html as html_lib
                title = html_lib.unescape(heading.group(1)).split(' | ')[0].strip()
                from search_titles import name as search_name
                title=search_name(site,'ko',title)
                desc = html_lib.unescape(description.group(1)).strip()
                if not title or len(desc)<18 or ' - 브라우저' in desc:
                    raise SiteError('Directory description is generic: ' + site)
                seen.add(site)
                return ('<article><h2>' + escape(title) + '</h2><p>' +
                        escape(desc) + '</p><a href="https://tb-' + site +
                        '.pages.dev/" rel="noopener noreferrer">도구 사용하기 ↗</a></article>')
            improved = re.sub(r'<article>.*?</article>', render_real_work_card, source, flags=re.S)
            if len(seen) != 30:
                raise SiteError('Expected exactly thirty distinct source-backed cards, got ' + str(len(seen)))
            directory.write_text(improved, encoding='utf-8')
        from bilingual_en import generate_work_catalog
        generate_work_catalog(out/'en'/'new-tools')
    # UNIFIED_DOMAIN_PHASE_1: serve proven bilingual browser-only utilities on
    # abreda.com/tools/<slug>/ and abreda.com/en/tools/<slug>/.
    # Legacy Pages domains remain live until redirects are separately verified.
    if slug == 'toolbox-hub':
        native=NATIVE_ROOT_TOOLS
        migrated=('csv-column-extractor','csv-empty-row-remover',
                  'jsonl-validator','srt-sdh-cleaner','vtt-cleaner')
        for tool_slug in migrated:
            source=SITES/tool_slug/'public'
            for lang,prefix in (('ko','tools'),('en','en/tools')):
                original=source/('index.html' if lang=='ko' else 'en/index.html')
                if not original.is_file():
                    raise SiteError('Missing bilingual tool: '+str(original))
                dest=out/prefix/tool_slug
                dest.mkdir(parents=True,exist_ok=True)
                html=original.read_text(encoding='utf-8')
                page_url='https://abreda.com/'+prefix+'/'+tool_slug+'/'
                html=re.sub(r'<link\s+rel=["\']canonical["\'][^>]*>','',html,flags=re.I)
                html=re.sub(r'<link\s+rel=["\']alternate["\'][^>]*hreflang=[^>]*>','',html,flags=re.I)
                ko_url='https://abreda.com/tools/'+tool_slug+'/'
                en_url='https://abreda.com/en/tools/'+tool_slug+'/'
                tags=('<link rel="canonical" href="'+page_url+'">'
                      '<link rel="alternate" hreflang="ko" href="'+ko_url+'">'
                      '<link rel="alternate" hreflang="en" href="'+en_url+'">'
                      '<link rel="alternate" hreflang="x-default" href="'+ko_url+'">')
                html=html.replace('</head>',tags+'</head>',1)
                # Copied standalone navigation must stay on this tool in both locales.
                html=html.replace('href="/ko/"', 'href="'+ko_url+'"')
                html=html.replace('href="/en/"', 'href="'+en_url+'"')
                (dest/'index.html').write_text(html,encoding='utf-8')
                # Copy only safe, referenced local assets from the same locale.
                origin_dir=original.parent
                for asset in origin_dir.iterdir():
                    if asset.is_file() and asset.suffix.lower() in ALLOWED_EXT and asset.name!='index.html':
                        shutil.copy2(asset,dest/asset.name)
        # Native tools are served as two real language pages on the same domain.
        # Their English HTML and functional JS are built from curated project-specific
        # editorial copy, not from auto-translating a Korean doorway.
        from bilingual_en import render_native, patch_korean, korean_editorial
        for tool_slug in native:
            source=SITES/tool_slug/'public'
            original=source/'index.html'
            dest=out/'tools'/tool_slug
            dest.mkdir(parents=True,exist_ok=True)
            html=original.read_text(encoding='utf-8')
            tool_canonical='https://abreda.com/tools/'+tool_slug+'/'
            en_url='https://abreda.com/en/tools/'+tool_slug+'/'
            html=patch_korean(html,tool_canonical,en_url)
            if '</main>' in html:html=html.replace('</main>',korean_editorial(tool_slug)+'</main>',1)
            else:html=html.replace('</body>',korean_editorial(tool_slug)+'</body>',1)
            (dest/'index.html').write_text(html,encoding='utf-8')
            for asset in source.iterdir():
                if asset.is_file() and asset.suffix.lower() in ALLOWED_EXT and asset.name!='index.html':
                    shutil.copy2(asset,dest/asset.name)
            render_native(tool_slug,out/'en'/'tools'/tool_slug)
        # The hub sitemap is a stable, single submitted index for both locales.
        # Include all already-listed hub URLs and the migrated tool URLs.
        sitemap=out/'sitemap.xml'
        if sitemap.is_file():
            xml=sitemap.read_text(encoding='utf-8')
            urls=['https://abreda.com/'+prefix+'/'+name+'/'
                  for name in migrated for prefix in ('tools','en/tools')]
            urls += ['https://abreda.com/'+prefix+'/'+name+'/' for name in native for prefix in ('tools','en/tools')]
            urls += ['https://abreda.com/en/new-tools/']
            additions=''.join('  <url><loc>'+url+'</loc></url>\n' for url in urls)
            if '</urlset>' not in xml:
                raise SiteError('Invalid hub sitemap: missing urlset close tag')
            xml=xml.replace('</urlset>',additions+'</urlset>')
            sitemap.write_text(xml,encoding='utf-8')
    # Reviewed, problem-first guides. Automatically include articles from new approved
    # webapps when they ship a substantive, bilingual blog.json.
    if slug == 'toolbox-hub':
        from blog_articles import generate_blog
        blog_urls=generate_blog(out)
        sitemap=out/'sitemap.xml'
        xml=sitemap.read_text(encoding='utf-8')
        if '</urlset>' not in xml:raise SiteError('Invalid hub sitemap')
        addition=''.join('  <url><loc>'+escape(url)+'</loc></url>\n'
                         for url in blog_urls if '<loc>'+escape(url)+'</loc>' not in xml)
        sitemap.write_text(xml.replace('</urlset>',addition+'</urlset>'),encoding='utf-8')
    # AUTO_RELEASE_RSS: one stable, human-useful announcement feed for each language.
    # The owner can connect these opt-in feeds to Metricool RSS Autolists.
    # Creating a feed does not authorize or perform social posting.
    if slug == 'toolbox-hub':
        from marketing import build_packets
        from release_feed import generate_feed
        published=build_packets()
        (out / 'feed.xml').write_bytes(generate_feed(published,'ko'))
        (out / 'en' / 'feed.xml').write_bytes(generate_feed(published,'en'))
    # Contextual cross-tool navigation. Only published tools, language-matched, no self-links.
    related_groups = {
      'csv-column-extractor':['csv-empty-row-remover','csv-merge-studio','jsonl-validator'],
      'csv-empty-row-remover':['csv-column-extractor','csv-merge-studio','jsonl-validator'],
      'csv-merge-studio':['csv-column-extractor','csv-empty-row-remover','jsonl-validator'],
      'jsonl-validator':['csv-column-extractor','csv-empty-row-remover','csv-merge-studio'],
      'novel-planner':['manuscript-lens'],
      'manuscript-lens':['novel-planner'],
      'srt-sdh-cleaner':['vtt-cleaner','subtitle-sync-studio'],
      'vtt-cleaner':['srt-sdh-cleaner','subtitle-sync-studio'],
      'subtitle-sync-studio':['srt-sdh-cleaner','vtt-cleaner'],
    }
    related_titles = {
      'csv-column-extractor':('CSV 열 선택 추출기','CSV Column Extractor','필요한 열만 골라 저장','Extract only the columns you need','▦'),
      'csv-empty-row-remover':('CSV 빈 행 제거기','CSV Empty Row Remover','빈 행과 공백 행 정리','Clean blank rows','⌫'),
      'csv-merge-studio':('CSV 병합·중복 제거','CSV Merge & Deduplicate','여러 CSV를 하나로 병합','Combine multiple CSV files','⇄'),
      'jsonl-validator':('JSONL 오류 검사기','JSONL Validator','잘못된 JSON 행 찾기','Find invalid JSON lines','{}'),
      'novel-planner':('웹소설 연재 설계실','Web Serial Planner','회차·복선·등장인물 관리','Plan chapters and characters','✎'),
      'manuscript-lens':('웹소설 원고돋보기','Manuscript Lens','반복 표현과 긴 문장 검사','Find repetition in writing','◉'),
      'srt-sdh-cleaner':('SRT 자막 효과음 정리','SRT SDH Cleaner','효과음과 화자 표시 정리','Remove SDH cues','▤'),
      'vtt-cleaner':('VTT 자막 정리기','VTT Subtitle Cleaner','VTT 자막 텍스트 정리','Clean VTT subtitles','▶'),
      'subtitle-sync-studio':('자막 싱크 조정기','Subtitle Sync Studio','자막 시간 오차 수정','Adjust subtitle timing','◷'),
    }
    def related_panel(current: str, lang: str) -> str:
        cards=[]
        for candidate in related_groups.get(current,[]):
            try:
                other,_=read_site(candidate)
            except (OSError,SiteError,ValueError):
                continue
            if not other.get('approved') or lang not in other.get('locales',[]): continue
            ko,en,ko_desc,en_desc,icon=related_titles[candidate]
            url=(other.get('canonical_url') or 'https://'+other['project']+'.pages.dev').rstrip('/')+'/' + ('en/' if lang=='en' else '')
            title,desc=(en,en_desc) if lang=='en' else (ko,ko_desc)
            cards.append('<a class="tb-related-link" href="'+escape(url,quote=True)+'"><span class="tb-related-icon" aria-hidden="true">'+escape(icon)+'</span><span><strong>'+escape(title)+'</strong><small>'+escape(desc)+'</small></span><span aria-hidden="true">↗</span></a>')
        if not cards:return ''
        heading='Try related tools' if lang=='en' else '함께 쓰면 좋은 도구'
        sub='Useful tools for the next step' if lang=='en' else '지금 작업과 관련된 기능'
        css='<style>.tb-related{font:14px/1.5 system-ui,-apple-system,sans-serif;color:#1b2b45;background:#f7f9fd;border:1px solid #dce5f1;border-radius:12px;padding:18px;box-sizing:border-box}.tb-related h2{font-size:18px;margin:0 0 5px}.tb-related p{font-size:12px;color:#64748b;margin:0 0 15px}.tb-related-link{display:flex;align-items:center;gap:10px;padding:11px 9px;background:#fff;border:1px solid #e2e8f0;border-radius:9px;margin:8px 0;text-decoration:none;color:#24364f;min-width:0}.tb-related-link:hover{border-color:#4b75df;box-shadow:0 2px 8px #17346b12}.tb-related-link span:nth-child(2){flex:1;min-width:0}.tb-related-link strong{display:block;font-size:13px}.tb-related-link small{display:block;color:#64748b;font-size:11px;margin-top:2px}.tb-related-icon{display:grid;place-items:center;width:35px;height:35px;flex:none;border-radius:9px;background:#eaf0ff;color:#315cce;font-weight:700;font-size:18px}@media(min-width:1160px){body.tb-with-related{padding-right:285px!important}.tb-related{position:fixed;top:28px;right:20px;width:245px;max-height:calc(100vh - 56px);overflow:auto;z-index:10}}@media(max-width:1159px){.tb-related{max-width:880px;margin:24px auto}}</style>'
        return css+'<aside class="tb-related" aria-label="'+escape(heading,quote=True)+'"><h2>'+heading+'</h2><p>'+sub+'</p>'+''.join(cards)+'</aside>'
    tracking_ids = {
        'csv-merge-studio': 'toolbox-csv-merge-studio',
        'novel-planner': 'toolbox-novel-planner',
        'manuscript-lens': 'toolbox-manuscript-lens',
        'toolbox-hub': 'catalog-toolbox-hub',
    }
    if slug in tracking_ids:
        (out / 'toolbox-traffic.js').write_text(
            (Path(__file__).with_name('traffic_beacon.js')).read_text(encoding='utf-8'),
            encoding='utf-8')
    html_pages = sorted(p for p in out.rglob('*.html') if p.is_file())
    # Private admin and smoke tests must not appear in public sitemaps.
    robots_source = out / 'robots.txt'
    disallow_all = robots_source.is_file() and bool(re.search(
        r'(?im)^\s*Disallow:\s*/\s*$', robots_source.read_text(encoding='utf-8')))
    localized = data.get('locales') == ['ko', 'en']
    migrated_tools = {'csv-column-extractor','csv-empty-row-remover','jsonl-validator','srt-sdh-cleaner','vtt-cleaner'} | set(NATIVE_ROOT_TOOLS)
    from hub_domains import BY_SLUG
    migrated_tools |= set(BY_SLUG)
    ko_canonical = ('https://abreda.com/tools/' + slug + '/') if slug in migrated_tools else canonical + '/'
    en_canonical = ('https://abreda.com/en/tools/' + slug + '/') if slug in migrated_tools else canonical + '/en/'
    alternatives = {'ko': ko_canonical, 'en': en_canonical} if localized else {}
    indexed_pages = []
    for p in html_pages:
        content = p.read_text(encoding='utf-8')
        rel = p.relative_to(out).as_posix()
        # Human-visible, genuinely tool-specific SEO guidance in both languages.
        from seo_guides import enrich_public_guide
        content = enrich_public_guide(slug, rel, content)
        if slug == 'toolbox-hub' and rel in ('index.html','en/index.html'):
            feed_ref='/feed.xml' if rel == 'index.html' else '/en/feed.xml'
            if 'application/rss+xml' not in content:
                content=content.replace('</head>','<link rel="alternate" type="application/rss+xml" title="ABREDA releases" href="'+feed_ref+'">\n</head>',1)
        if 'rel="icon"' not in content and "rel='icon'" not in content:
            content = content.replace('</head>',
                '<link rel="icon" type="image/svg+xml" sizes="any" href="/favicon.svg">\n</head>', 1)
        page_url = canonical + ('/' if rel == 'index.html' else
                                '/en/' if rel == 'en/index.html' else '/' + rel)
        if localized and rel in ('index.html', 'en/index.html', 'ko/index.html'):
            page_url = en_canonical if rel == 'en/index.html' else ko_canonical
            content = re.sub(r'<link\s+rel=[\"\']canonical[\"\'][^>]*>', '', content, flags=re.I)
            content = re.sub(r'<link\s+rel=[\"\']alternate[\"\'][^>]*hreflang=[^>]*>', '', content, flags=re.I)
        if 'rel="canonical"' not in content and "rel='canonical'" not in content:
            content = content.replace('</head>',
                '<link rel="canonical" href="' + escape(page_url, quote=True) + '">\n</head>', 1)
        if localized and rel in ('index.html', 'en/index.html', 'ko/index.html') and 'hreflang=' not in content:
            tags = ''.join('<link rel="alternate" hreflang="' + lang + '" href="' +
                           escape(url, quote=True) + '">' for lang, url in alternatives.items())
            tags += '<link rel="alternate" hreflang="x-default" href="' + \
                    escape(alternatives['ko'], quote=True) + '">'
            content = content.replace('</head>', tags + '\n</head>', 1)
        if 'href="/favicon.ico"' not in content:
            content = content.replace('</head>',
                '<link rel="icon" type="image/x-icon" href="/favicon.ico">\n</head>', 1)
        if slug in related_groups and rel in ('index.html','en/index.html') and '</body>' in content:
            lang='en' if rel=='en/index.html' else 'ko'
            sidebar=related_panel(slug,lang)
            if sidebar:
                content=content.replace('<body','<body class="tb-with-related"',1) if '<body>' in content else content
                content=content.replace('</body>',sidebar+'</body>',1)
        # A single authentic brand-navigation link. Do not link to private admin.
        if slug not in {'toolbox-hub','toolbox-admin','deployment-check'} \
                and rel in {'index.html','en/index.html'} \
                and 'https://abreda.com/' not in content:
            caption=('Browse other useful web tools' if rel=='en/index.html' else
                     '아브레다의 다른 무료 웹 도구 보기')
            footer=('<footer style="padding:18px 12px;text-align:center;font-size:.9rem">'+
                    '<a href="https://abreda.com/" rel="noopener noreferrer">'+
                    caption+'</a></footer>')
            content=content.replace('</body>',footer+'</body>',1)
        # All remaining public tools use a separate privacy-minimal collector.
        # The original four-site traffic collector and metrics are unchanged.
        # Cover every public standalone tool, not just the original curated subset.
        # The collector checks a registered site ID and allowed origin server-side.
        # Keep the original legacy sites on their historical collector only.
        public_tracking_slug = None
        if slug not in tracking_ids and slug not in {'toolbox-admin', 'deployment-check'}:
            if rel in ('index.html', 'en/index.html'):
                public_tracking_slug = slug
        if slug == 'toolbox-hub':
            match = re.fullmatch(r'(?:en/)?tools/([a-z0-9-]+)/index[.]html', rel)
            if match:
                public_tracking_slug = match.group(1)
        if public_tracking_slug and '</body>' in content and 'toolbox-public-traffic.js' not in content:
            content = content.replace('</body>',
                '<script defer src="https://abreda.com/toolbox-public-traffic.js" data-toolbox-site="tb-' +
                public_tracking_slug + '"></script></body>', 1)
        legacy_page = slug in tracking_ids and not (slug == 'toolbox-hub' and re.fullmatch(r'(?:en/)?tools/[^/]+/index[.]html', rel))
        if legacy_page:
            # Original sites are registered only with the legacy collector. Remove
            # the later unregistered public tag, keeping their historical IDs.
            content = re.sub(r'<script\b[^>]*src=["\']https://abreda[.]com/toolbox-public-traffic[.]js["\'][^>]*>\s*</script>', '', content, flags=re.I)
        if legacy_page and '</body>' in content and ('data-toolbox-site="' + tracking_ids[slug] + '"') not in content:
            content = content.replace('</body>',
                '<script defer src="/toolbox-traffic.js" data-toolbox-site="' +
                tracking_ids[slug] + '"></script></body>', 1)
        is_noindex = any('noindex' in tag.lower() for tag in
                         re.findall(r'<meta[^>]+>', content, flags=re.I)
                         if 'name="robots"' in tag.lower() or "name='robots'" in tag.lower())
        public_page = not disallow_all and not is_noindex and not any(x in {'admin', 'private'} for x in p.relative_to(out).parts)
        measurement_id = data.get('ga4_measurement_id')
        if measurement_id and data.get('ga4_collection_enabled', False) and public_page and '</head>' in content:
            # Property IDs (numeric) are not measurement IDs. Never invent a tag.
            if 'googletagmanager.com/gtag/js' in content or re.search(r'gtag\s*\(', content):
                raise SiteError(f'{slug}: existing Google tag must be reconciled before GA4 installation: {rel}')
            shutil.copy2(Path(__file__).with_name('ga4-consent.js'), out / 'toolbox-ga4.js')
            title_match = re.search(r'<title>(.*?)</title>', content, flags=re.I | re.S)
            import html as html_lib
            page_title = html_lib.unescape(title_match.group(1)) if title_match else data['title']
            tag = ('<script defer src="/toolbox-ga4.js" data-measurement-id="' + measurement_id +
                   '" data-page-title="' + escape(page_title, quote=True) + '"></script>\n')
            content = content.replace('</head>', tag + '</head>', 1)
        p.write_text(content, encoding='utf-8')
        if public_page:
            indexed_pages.append(page_url)
    if not (out / 'favicon.svg').is_file():
        (out / 'favicon.svg').write_text(render_icon(data['title'], slug), encoding='utf-8')
    # AUTO_SEARCH_ICO: supported favicon format for Google Search results.
    if not (out / 'favicon.ico').is_file():
        (out / 'favicon.ico').write_bytes(render_ico(data['title'], slug))
    if not (out / 'sitemap.xml').exists():
        xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        xml += ''.join('  <url><loc>' + escape(url) + '</loc></url>\n' for url in dict.fromkeys(indexed_pages))
        (out / 'sitemap.xml').write_text(xml + '</urlset>\n', encoding='utf-8')
    if not (out / 'robots.txt').exists():
        (out / 'robots.txt').write_text(
            'User-agent: *\nAllow: /\nSitemap: ' + canonical + '/sitemap.xml\n',encoding='utf-8')
    if slug in migrated_tools:
        robots = out / 'robots.txt'
        text = robots.read_text(encoding='utf-8')
        text = re.sub(r'(?im)^Sitemap:.*$', 'Sitemap: https://abreda.com/sitemap.xml', text)
        if 'Sitemap:' not in text:
            text += '\nSitemap: https://abreda.com/sitemap.xml\n'
        robots.write_text(text, encoding='utf-8')
    # AUTO_ADMIN_CATALOG: build a current, non-sensitive catalog for the manager.
    # New approved public sites appear automatically after the manager redeploys.
    if slug == 'toolbox-admin':
        from hub_domains import canonical_pair
        catalog = []
        for other in site_list():
            if other in {'toolbox-admin', 'deployment-check'}:
                continue
            site_config, _ = read_site(other)
            if not site_config.get('approved'):
                continue
            pair=canonical_pair(other) if site_config.get('deploy_mode')=='hub_only' else None
            catalog.append({
                'slug': other,
                'title': site_config['title'],
                'description': site_config['description'],
                'url': pair[0] if pair else ('https://abreda.com/tools/'+other+'/' if other in NATIVE_ROOT_TOOLS else (site_config.get('canonical_url') or f"https://{site_config['project']}.pages.dev") + '/'),
                'repo': 'https://github.com/ghfmf1-coder/my-daily-life',
                'category': '공개 도구',
                'locales': site_config.get('locales', ['ko'])
            })
        (out / 'sites-catalog.json').write_text(
            json.dumps({'version': 1, 'sites': catalog}, ensure_ascii=False, indent=2),
            encoding='utf-8')
    # AUTO_PROMOTION_PACKETS: human-reviewed, platform-compliant promotion library.
    if slug == 'toolbox-admin':
        from marketing import build_packets
        (out / 'promotion-packets.json').write_text(
            json.dumps(build_packets(),ensure_ascii=False,indent=2),encoding='utf-8')
    if slug == 'toolbox-hub':
        from hub_domains import integrate
        integrate(out,data)
        from search_titles import patch_hub
        patch_hub(out)
        from seo_quality import improve_hub
        improve_hub(out)
        # AdSense ownership verification: only the public ABREDA hub, including
        # generated bilingual tools and articles, after all HTML generation.
        adsense_tag = ('<script async src="https://pagead2.googlesyndication.com/pagead/js/'
                       'adsbygoogle.js?client=ca-pub-1802341703309961" crossorigin="anonymous"></script>')
        for page in out.rglob('*.html'):
            if any(part in {'admin', 'private'} for part in page.relative_to(out).parts):
                continue
            markup = page.read_text(encoding='utf-8')
            if re.search(r'<meta\b[^>]*\bname=["\']robots["\'][^>]*\bnoindex\b[^>]*>', markup, re.I):
                continue
            if 'pagead2.googlesyndication.com/pagead/js/adsbygoogle.js' in markup:
                if markup.count(adsense_tag) != 1:
                    raise SiteError(f'Unexpected AdSense configuration: {page}')
                continue
            markup, count = re.subn(r'</head\s*>', lambda m: adsense_tag + '\n' + m.group(0), markup, count=1, flags=re.I)
            if count:
                page.write_text(markup, encoding='utf-8')
        from canonical_redirects import native_aliases, write_hub_alias
        from hub_domains import legacy_routes
        write_hub_alias(out, [*legacy_routes(), *native_aliases()])
    elif slug in BY_SLUG or slug == 'toolbox-admin':
        from hub_domains import rewrite_links
        for file in out.rglob('*'):
            if file.is_file() and file.suffix in ('.xml','.json'):
                file.write_text(rewrite_links(file.read_text()))
    if slug != 'toolbox-hub':
        from canonical_redirects import native_aliases, write_alias
        from hub_domains import legacy_routes
        row=next((r for r in (*legacy_routes(), *native_aliases(slug)) if r['source']=='factory' and r['slug']==slug),None)
        if row:
            write_alias(out,row)
    return data, canonical