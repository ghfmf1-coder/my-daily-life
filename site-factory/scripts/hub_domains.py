"""Mount reviewed, stateless existing tools in the existing Abreda hub.

The route manifest is explicit. No project or DNS creation, no user data migration.
Only documented legacy Pages hosts redirect to the corresponding hub tool.
"""
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from html import escape, unescape
from search_titles import patch_page
import json,re,shutil,tempfile
ROOT=Path(__file__).resolve().parents[2]
def manual_hub_routes(sites_root):
    """Discover approved bilingual file-based apps; never create Pages projects."""
    rows=[]
    for path in sorted(sites_root.glob('*/site.json')):
        data=json.loads(path.read_text())
        if not (data.get('approved') is True and data.get('deploy_mode')=='hub_only'
                and data.get('generated_en') is not True):
            continue
        slug=data.get('slug')
        if slug!=path.parent.name or not re.fullmatch(r'[a-z0-9][a-z0-9-]{1,39}',str(slug)):
            raise ValueError('Invalid hub-only slug: '+str(slug))
        if data.get('locales')!=['ko','en']:
            raise ValueError('Hub-only apps require actual ko/en pages: '+slug)
        project=data.get('project','')
        if project!='tb-'+slug:
            raise ValueError('Hub-only project/siteId must be tb-'+slug)
        rows.append({'slug':slug,'source':'factory','project':project,
                     'old_url':'https://'+project+'.pages.dev/',
                     'ko_url':'https://abreda.com/tools/'+slug+'/',
                     'en_url':'https://abreda.com/en/tools/'+slug+'/'})
    return rows

def legacy_routes():
    return json.loads((ROOT/'site-factory/ops/domain-routes.json').read_text())['routes']

ROUTES=legacy_routes()
_existing={row['slug'] for row in ROUTES}
ROUTES += [row for row in manual_hub_routes(ROOT/'site-factory/sites') if row['slug'] not in _existing]
BY_SLUG={r['slug']:r for r in ROUTES}

def canonical_pair(slug):
    row=BY_SLUG.get(slug)
    return (row['ko_url'],row['en_url']) if row else None

def rewrite_links(text):
    # Longest first: English documents are not children of the Korean tool URL.
    from canonical_redirects import native_aliases
    for r in (*ROUTES, *native_aliases()):
        text=text.replace(r['old_url']+'en/',r['en_url']).replace(r['old_url'],r['ko_url'])
    return text

def mount_html(text,row,language,config):
    old=row['old_url']+('en/' if language=='en' else '')
    def attr(m):
        name,q,raw=m.groups();value=unescape(raw)
        if not value or value.startswith(('#','data:','mailto:','javascript:')):return m.group(0)
        absolute=urljoin(old,value);p=urlsplit(absolute)
        if p.netloc!=urlsplit(old).netloc:return m.group(0)
        path=p.path
        if path in ('/','/index.html','/ko/','/ko/index.html'):target=row['ko_url']
        elif path in ('/en','/en/','/en/index.html'):target=row['en_url']
        # Preserve explicit hub URLs embedded before the tool is mounted.
        elif value.startswith(urlsplit(row['ko_url']).path):
            target='https://abreda.com'+path
        elif re.fullmatch(r'/(?:en/)?(?:privacy|terms|contact)(?:[.]html|/)?',path):
            target='https://abreda.com'+path
        else:target=row['ko_url']+path.lstrip('/')
        if p.query:target+='?'+p.query
        if p.fragment:target+='#'+p.fragment
        return name+'='+q+escape(target,quote=True)+q
    # Only HTML attributes; never rewrite application JavaScript or uploaded data.
    text=re.sub(r'\b(href|src|action)\s*=\s*([\"\'])(.*?)\2',attr,text,flags=re.I)
    text=re.sub(r'<link\b(?=[^>]*\brel=[\"\']canonical[\"\'])[^>]*>','',text,flags=re.I)
    text=re.sub(r'<link\b(?=[^>]*\bhreflang=)[^>]*>','',text,flags=re.I)
    text=re.sub(r'<script\b[^>]*src=[\"\'][^\"\']*toolbox-ga4[.]js[^\"\']*[\"\'][^>]*>\s*</script>','',text,flags=re.I)
    tags='<link rel="canonical" href="'+row[language+'_url']+'">'
    tags+=''.join('<link rel="alternate" hreflang="'+lang+'" href="'+row[lang+'_url']+'">' for lang in ('ko','en'))
    tags+='<link rel="alternate" hreflang="x-default" href="'+row['ko_url']+'">'
    title=re.search(r'<title>(.*?)</title>',text,re.I|re.S).group(1)
    if config.get("ga4_measurement_id") and config.get("ga4_collection_enabled"):
        tags+='<script defer src="/toolbox-ga4.js" data-measurement-id="'+config["ga4_measurement_id"]+'" data-page-title="'+escape(unescape(title),quote=True)+'"></script>'
    if 'toolbox-public-traffic.js' not in text:
        text=text.replace('</body>','<script defer src="https://abreda.com/toolbox-public-traffic.js" data-toolbox-site="tb-'+row['slug']+'"></script></body>')
    return text.replace('</head>',tags+'</head>',1)

def add_context(text, slug, language):
    """Link to the relevant next task on the same language version."""
    english = language == 'en'
    prefix = '/en' if english else ''
    links = {
        'image-compress-lab': ('detail-image-review', '압축한 상품 이미지 규격 확인', 'Check product image dimensions after compression'),
        'aspect-ratio-calculator': ('detail-image-review', '상품 사진 여러 장의 크기 검사', 'Check a batch of product photos'),
        'csv-column-extractor': ('csv-file-splitter', '열 추출 후 CSV를 여러 파일로 나누기', 'Split the extracted CSV into smaller files'),
        'csv-empty-row-remover': ('csv-file-splitter', '빈 행을 제거한 CSV 분할', 'Split your cleaned CSV'),
        'pdf-page-workshop': ('pdf-compressor', '정리한 PDF 용량 줄이기', 'Compress the reordered PDF'),
        'sha256-file-checksum-verifier': ('bulk-file-renamer', '검증한 파일 이름 일괄 변경', 'Batch rename the verified files'),
        'word-character-counter': ('reading-time-calculator', '남은 책 분량으로 독서 시간 계산', 'Estimate reading time from pages remaining'),
    }
    if slug in links:
        target, ko, en = links[slug]
        path = f'{prefix}/tools/{target}/'
        if path not in text and '</main>' in text:
            text = text.replace('</main>', f'<p><a href="{path}">{en if english else ko}</a></p></main>', 1)
    if slug == 'detail-image-review':
        if english:
            summary = 'Check product images for width below 800 px, height above 20,000 px or size above 5 MB. Export flagged filenames and measurements to CSV.'
            guide = """<h2>How to read the image report</h2>
            <p>Select images up to 20 MB each. Each row represents one warning. A tall, heavy image can appear twice. Files without warnings have no individual row.</p>
            <p>For a width warning, check the original export before resizing. For a height warning, consider splitting the layout between sections. For a size warning, compare text sharpness after compression.</p>
            <p>These thresholds belong to this checker. Compare them with your marketplace requirements. The checker cannot detect cropped text or verify image rights.</p>
            <a href="/en/tools/image-compress-lab/">Compress an oversized image</a>"""
        else:
            summary = '상품 이미지의 너비 800px 미만, 높이 20,000px 초과, 용량 5MB 초과 항목을 찾아 파일명과 측정값을 CSV로 저장합니다.'
            guide = """<h2>상품 이미지 검사표 읽는 법</h2>
            <p>파일당 20MB 이하인 이미지를 선택하세요. 경고 한 건이 한 줄입니다. 세로가 길고 용량도 큰 파일은 두 줄로 나오며 경고가 없는 파일은 개별 행이 없습니다.</p>
            <p>너비가 부족하면 원본의 내보내기 설정을 확인하세요. 세로가 긴 상세 페이지는 문단 사이에서 나누고, 용량이 큰 이미지는 압축 전후 작은 글자의 선명도를 비교하세요.</p>
            <p>위 기준은 이 도구의 점검 기준입니다. 판매처별 등록 규정과 별도로 대조하세요. 잘린 글자나 저작권은 확인할 수 없습니다.</p>
            <a href="/tools/image-compress-lab/">용량이 큰 사진 압축하기</a>"""
        text = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{summary}">', text)
        text = re.sub(r'(<h1>.*?</h1>\s*<p>).*?</p>', lambda m: m[1]+summary+'</p>', text, count=1)
        text = re.sub(r'(<section class="toolbox-real-guide"[^>]*>).*?</section>', lambda m: m[1]+guide+'</section>', text, count=1, flags=re.S)
        text = text.replace('이미지 파일을 선택하고 너비·높이·비율·크기 항목을 검사하세요.', '사진을 선택하고 검사·제작 실행을 누른 뒤 경고가 나온 파일명을 확인하세요.')
        if english:
            text = text.replace('Check image dimensions, ratio and file size before publishing a product detail page.', 'Review a batch of product photos before uploading a listing.')
            text = text.replace('Choose product listing images and review per-image width, height and file size information.', 'Select the files, run the check and compare flagged filenames with the original exports.')
            text = text.replace('aria-label="이용 안내"', 'aria-label="Image report guide"')
            for ko, en in [("'검사 결과 '+rows.length+'건'", "'Results: '+rows.length"),
                           ('기본 검사 완료','Check complete'),('탐지 항목 0개','No flags'),
                           ('별도의 상세 검증이 필요할 수 있습니다.','Check the listing requirements separately.'),
                           ('파일을 선택하세요','Choose an image'),('20MB 이하 파일 필요','Each file must be 20 MB or smaller'),
                           ('처리 실패: ','Could not process image: '),('너비 점검','Width'),('세로 길이 점검','Height'),('용량 점검','File size'),
                           ("'항목','검사 결과','상세'", "'Check','File','Measurement'")]:
                text = text.replace(ko, en)
    return text

def integrate(out,config):
    from factory import PageParser, prepare
    from bilingual_en import generate_work
    for row in ROUTES:
        slug=row['slug']
        with tempfile.TemporaryDirectory() as tmp:
            source=Path(tmp)/'public'
            if row['source']=='factory':
                site_config,_=prepare(slug,source)
            else:
                site_config={}
                shutil.copytree(ROOT/'work-sites'/slug/'public',source)
                generate_work(slug,public_root=source)
            ko=out/'tools'/slug;en=out/'en/tools'/slug
            if ko.exists() or en.exists():raise ValueError('Route conflict: '+slug)
            # Preserve the complete source asset tree; no flattened filenames.
            shutil.copytree(source,ko,ignore=shutil.ignore_patterns("*.html", "robots.txt", "sitemap.xml", "_worker.js", "_routes.json"));en.mkdir(parents=True)
            for language,target in [('ko',ko),('en',en)]:
                original=source/('index.html' if language=='ko' else 'en/index.html')
                text=mount_html(original.read_text(),row,language,config)
                if site_config.get('title_en'):
                    title=site_config['title_en' if language=='en' else 'title']
                    text=patch_page(text,slug,language,title)
                    if not re.search(r'"@type"\s*:\s*"(?:Web|Software)Application"',text):
                        parser=PageParser()
                        parser.feed(text)
                        schema={'@context':'https://schema.org','@type':'WebApplication',
                                'name':title,'description':parser.description,'inLanguage':language,
                                'url':row[language+'_url'],'operatingSystem':'Any'}
                        payload=json.dumps(schema,ensure_ascii=False).replace('<',r'\u003c')
                        text=text.replace('</head>','<script type="application/ld+json">'+payload+'</script></head>',1)
                (target/'index.html').write_text(text)
    # Update catalogues, blog tool links, JSON-LD and published navigation together.
    for path in out.rglob('*'):
        if path.is_file() and path.suffix in ('.html','.xml','.json'):
            content=path.read_text();updated=rewrite_links(content)
            # Native tools are already in the hub before migrated routes are mounted.
            match = re.fullmatch(r'(en/)?tools/([^/]+)/index[.]html', path.relative_to(out).as_posix())
            if match:
                updated = add_context(updated, match[2], 'en' if match[1] else 'ko')
            if content!=updated:path.write_text(updated)
    sitemap=out/'sitemap.xml';xml=sitemap.read_text()
    urls=[row[lang+'_url'] for row in ROUTES for lang in ('ko','en')]
    additions=''.join('<url><loc>'+u+'</loc></url>\n' for u in urls if '<loc>'+u+'</loc>' not in xml)
    sitemap.write_text(xml.replace('</urlset>',additions+'</urlset>'))
