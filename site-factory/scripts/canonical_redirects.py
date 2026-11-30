"""Generate host-scoped permanent redirects for documented Pages migrations."""
import json
from html.parser import HTMLParser
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

ORIGIN = 'https://abreda.com'
HUB_ALIAS = 'tb-toolbox-hub.pages.dev'
KO_PATHS = ('/', '/index.html', '/ko', '/ko/', '/ko/index.html')
EN_PATHS = ('/en', '/en/', '/en/index.html')

def native_aliases(only_slug=None):
    from factory import NATIVE_ROOT_TOOLS, read_site
    slugs = ('csv-column-extractor','csv-empty-row-remover','jsonl-validator','srt-sdh-cleaner','vtt-cleaner',*NATIVE_ROOT_TOOLS)
    for slug in slugs:
        if only_slug is not None and slug != only_slug:
            continue
        config,_=read_site(slug)
        if config['approved'] and config.get('deploy_mode')!='hub_only':
            yield {'slug':slug,'source':'factory','project':config['project'],
                   'old_url':'https://'+config['project']+'.pages.dev/',
                   'ko_url':f'{ORIGIN}/tools/{slug}/','en_url':f'{ORIGIN}/en/tools/{slug}/'}

def write_worker(out, host, paths, include=None):
    data=json.dumps({'host':host,'paths':paths},ensure_ascii=True,separators=(',',':'))
    worker=(
        'const {host,paths}='+data+';\n'
        'export default {fetch(request, env) {\n'
        '  const url = new URL(request.url);\n'
        '  if (url.hostname === host && (request.method === "GET" || request.method === "HEAD") && Object.hasOwn(paths, url.pathname)) {\n'
        '    return Response.redirect(paths[url.pathname] + url.search, 301);\n'
        '  }\n  return env.ASSETS.fetch(request);\n}};\n')
    files={'_worker.js':worker,'_routes.json':json.dumps({'version':1,'include':include or sorted(paths),'exclude':[]})}
    for name,content in files.items():
        path=out/name
        if path.exists() and path.read_text(encoding='utf-8')!=content:
            raise ValueError('Cannot replace an existing Pages function or route manifest: '+host)
    for name,content in files.items():
        (out/name).write_text(content,encoding='utf-8')

def write_alias(out,row):
    host=row['project']+'.pages.dev'
    if row['old_url']!='https://'+host+'/':
        raise ValueError('Legacy host does not match its existing Pages project')
    if any(row[f'{lang}_url']!=f'{ORIGIN}/{prefix}tools/{row["slug"]}/' for lang,prefix in [('ko',''),('en','en/')]):
        raise ValueError('Unexpected migrated destination: '+row['slug'])
    paths={**dict.fromkeys(KO_PATHS,row['ko_url']),**dict.fromkeys(EN_PATHS,row['en_url'])}
    write_worker(out,host,paths)

class SeoLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals=[]
        self.languages={}
        self.robots=[]
        self.anchors=[]
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='link' and attrs.get('rel')=='canonical':
            self.canonicals.append(attrs.get('href'))
        if tag=='link' and attrs.get('rel')=='alternate' and 'hreflang' in attrs:
            self.languages.setdefault(attrs['hreflang'],[]).append(attrs.get('href'))
        if tag=='meta' and attrs.get('name','').lower() in {'robots','googlebot'}:
            self.robots.append(attrs.get('content','').lower())
        if tag=='a' and attrs.get('href'):
            self.anchors.append(attrs['href'])

def check_hub(out, rows):
    urls=[n.text for n in ET.parse(out/'sitemap.xml').findall('.//{*}loc')]
    if not urls or len(urls)!=len(set(urls)):
        raise ValueError('Duplicate or empty Abreda sitemap')
    paths={}
    listed=set(urls)
    for url in urls:
        if not url or not url.startswith(ORIGIN+'/') or urlsplit(url).query or urlsplit(url).fragment:
            raise ValueError('Non-canonical Abreda sitemap URL: '+str(url))
        path=urlsplit(url).path
        if path.endswith('/'):
            page=out/path.lstrip('/')/'index.html'
            variants={path,path.rstrip('/') or '/',path+'index.html'}
        else:
            page=out/path.lstrip('/')
            variants={path}
            if not page.is_file():
                page=page.with_suffix('.html') if page.with_suffix('.html').is_file() else page/'index.html'
        if not page.is_file():
            raise ValueError('Sitemap path has no built page: '+path)
        paths.update(dict.fromkeys(variants,url))
    retired={urlsplit(r['old_url']).hostname for r in rows}|{HUB_ALIAS}
    for row in rows:
        for lang in ('ko','en'):
            url=row[lang+'_url']
            if url not in listed:
                raise ValueError('Missing migrated route in sitemap: '+url)
            page=out/urlsplit(url).path.strip('/')/'index.html'
            parser=SeoLinks()
            parser.feed(page.read_text(encoding='utf-8'))
            if parser.canonicals!=[url] or any('noindex' in x for x in parser.robots):
                raise ValueError('Invalid canonical or noindex on migrated target: '+url)
            for alternate in ('ko','en'):
                if parser.languages.get(alternate)!=[row[alternate+'_url']]:
                    raise ValueError('Invalid hreflang on migrated target: '+url)
            if any(urlsplit(a).hostname in retired for a in parser.anchors):
                raise ValueError('Migrated target links to legacy host: '+url)
    return paths

def write_hub_alias(out, rows):
    paths=check_hub(out,rows)
    paths['/sitemap.xml']=ORIGIN+'/sitemap.xml'
    include=['/en/*','/tools/*','/blog/*']
    include+=sorted(p for p in paths if not p.startswith(('/en/','/tools/','/blog/')))
    write_worker(out,HUB_ALIAS,paths,include)
