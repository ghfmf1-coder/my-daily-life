"""ABREDA public-build inventory and release freeze; not an AdSense approval test."""
import argparse, json, re
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin
from collections import Counter
from factory import prepare, ROOT
from blog_articles import load
from quality_reform import category_for

ORIGIN='https://abreda.com'
CONTENT=re.compile(r'^/(?:en/)?(?:tools|blog)/[^/]+/$')
class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical=[];self.headings=0;self.links=[];self.images=[];self.noindex=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='link' and a.get('rel')=='canonical':self.canonical.append(a.get('href'))
        if tag=='h1':self.headings+=1
        if tag=='a' and a.get('href'):self.links.append(a['href'])
        if tag=='img':self.images.append(a.get('src',''))
        if tag=='meta' and a.get('name','').lower()=='robots':
            self.noindex='noindex' in a.get('content','').lower()

def file_for(out,path):
    p=out/path.lstrip('/')
    if p.is_file():return p
    if (p/'index.html').is_file():return p/'index.html'
    if p.with_suffix('.html').is_file():return p.with_suffix('.html')
    return None

def audit(out,baseline):
    urls=[n.text for n in ET.parse(out/'sitemap.xml').findall('.//{*}loc')]
    public={u for u in urls if urlsplit(u).netloc=='abreda.com' and CONTENT.fullmatch(urlsplit(u).path)}
    original=set(baseline['urls'])
    posts={p['slug']:p for p in load()}
    rows=[]
    for url in sorted(set(urls)):
        path=urlsplit(url).path
        lang='en' if path.startswith('/en/') else 'ko'
        kind='blog' if re.fullmatch(r'/(?:en/)?blog/[^/]+/',path) else 'tool' if re.fullmatch(r'/(?:en/)?tools/[^/]+/',path) else 'navigation'
        target=file_for(out,path);flags=[]
        row={'url':url,'kind':kind,'locale':lang,'build_file_exists':bool(target),
             'human_review':'unverified','actual_browser_execution':'unverified','search_performance':'unavailable'}
        if not target:
            flags.append('missing_build_file')
        elif target.suffix=='.html':
            parser=Page();parser.feed(target.read_text(encoding='utf-8'))
            row.update({'canonical':parser.canonical,'h1_count':parser.headings,'noindex':parser.noindex,'image_count':len(parser.images)})
            if parser.canonical!=[url]:flags.append('canonical_mismatch')
            if parser.headings!=1:flags.append('h1_count_review')
            if parser.noindex:flags.append('noindex_in_sitemap')
            missing=set()
            for link in parser.links:
                full=urlsplit(urljoin(url,link))
                if full.netloc=='abreda.com' and full.scheme in ('http','https') and not file_for(out,full.path):missing.add(full.path)
            if missing:flags.append('internal_link_review')
            row['unresolved_internal_paths']=sorted(missing)
        if kind=='blog':
            post=posts.get(path.rstrip('/').split('/')[-1])
            row['reproducible_fixture_documented']=bool((post or {}).get('verification'))
            row['primary_source_links']=sum(1 for s in (post or {}).get('sources',[]) if s.get('locale',lang)==lang)
            if not row['primary_source_links']:flags.append('primary_source_review')
            flags.append('editorial_originality_and_evidence_review')
        elif kind=='tool':
            row['category']=category_for(path.rstrip('/').split('/')[-1])
            if row['category']=='other':flags.append('category_review')
            flags.append('functional_and_mobile_review')
        row['flags']=flags;rows.append(row)
    return {'scope':'generated ABREDA public hub; external sources, live images, user value and human review not certified',
            'sitemap_urls':len(urls),'duplicate_sitemap_urls':len(urls)-len(set(urls)),
            'new_content_urls':sorted(public-original),'missing_baseline_urls':sorted(original-public),
            'counts_by_kind':dict(Counter(r['kind'] for r in rows)),
            'flags':dict(Counter(f for r in rows for f in r['flags'])),
            'rows':rows}

def main():
    p=argparse.ArgumentParser();p.add_argument('--report',required=True);p.add_argument('--enforce-freeze',action='store_true');a=p.parse_args()
    baseline=json.loads((ROOT/'ops'/'quality-freeze-baseline.json').read_text())
    with TemporaryDirectory() as tmp:
        out=Path(tmp)/'hub';prepare('toolbox-hub',out);report=audit(out,baseline)
    dest=Path(a.report);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='rows'},ensure_ascii=False,indent=2))
    if a.enforce_freeze and (report['new_content_urls'] or report['missing_baseline_urls'] or report['duplicate_sitemap_urls']):
        raise SystemExit('Editorial freeze: new or removed public content URL, or duplicate sitemap. Resolve with explicit owner-approved baseline change.')
if __name__=='__main__':main()
