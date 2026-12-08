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
            if content!=updated:path.write_text(updated)
    sitemap=out/'sitemap.xml';xml=sitemap.read_text()
    urls=[row[lang+'_url'] for row in ROUTES for lang in ('ko','en')]
    additions=''.join('<url><loc>'+u+'</loc></url>\n' for u in urls if '<loc>'+u+'</loc>' not in xml)
    sitemap.write_text(xml.replace('</urlset>',additions+'</urlset>'))
