"""Protect the first-phase unified-domain migration from homepage fallbacks."""
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import factory

class UnifiedRoutesTests(unittest.TestCase):
    def test_migrated_tool_routes_and_sitemap(self):
        migrated=('csv-column-extractor','csv-empty-row-remover','jsonl-validator',
                  'srt-sdh-cleaner','vtt-cleaner')
        with tempfile.TemporaryDirectory() as tmp:
            factory.prepare('toolbox-hub',Path(tmp)/'build')
            root=Path(tmp)/'build'
            sitemap=(root/'sitemap.xml').read_text(encoding='utf-8')
            for slug in migrated:
                for prefix,lang in (('tools','ko'),('en/tools','en')):
                    url=f'https://abreda.com/{prefix}/{slug}/'
                    page=root/prefix/slug/'index.html'
                    self.assertTrue(page.is_file(),str(page))
                    html=page.read_text(encoding='utf-8')
                    self.assertIn(f'<html lang="{lang}"',html)
                    self.assertIn(f'<link rel="canonical" href="{url}">',html)
                    self.assertIn(f'<loc>{url}</loc>',sitemap)
                    self.assertIn(f'https://abreda.com/tools/{slug}/',html)
                    self.assertIn(f'https://abreda.com/en/tools/{slug}/',html)
                    self.assertNotIn('AUTO_CATALOG_CARDS',html)
                    self.assertNotIn('href="/ko/"',html)
                    self.assertNotIn('href="/en/"',html)
            ko=(root/'index.html').read_text(encoding='utf-8')
            en=(root/'en/index.html').read_text(encoding='utf-8')
            for slug in migrated:
                self.assertIn(f'https://abreda.com/tools/{slug}/',ko)
                self.assertIn(f'https://abreda.com/en/tools/{slug}/',en)

    def test_legacy_aliases_share_hub_canonical(self):
        import xml.etree.ElementTree as ET
        for slug in ('csv-column-extractor','csv-empty-row-remover','jsonl-validator','srt-sdh-cleaner','vtt-cleaner'):
            with tempfile.TemporaryDirectory() as tmp:
                out=Path(tmp)/'build'
                factory.prepare(slug,out)
                for rel,prefix in [('index.html','tools'),('ko/index.html','tools'),('en/index.html','en/tools')]:
                    text=(out/rel).read_text()
                    self.assertIn(f'<link rel="canonical" href="https://abreda.com/{prefix}/{slug}/">',text)
                    self.assertNotIn('.pages.dev/', text.split('</head>')[0])
                urls=[x.text for x in ET.parse(out/'sitemap.xml').findall('.//{*}loc')]
                self.assertEqual(len(urls),len(set(urls)))
                self.assertIn('Sitemap: https://abreda.com/sitemap.xml',(out/'robots.txt').read_text())

    def test_redirects_match_only_legacy_html_and_preserve_locale_and_query(self):
        import json
        import subprocess
        from canonical_redirects import native_aliases
        with tempfile.TemporaryDirectory() as tmp:
            dir=Path(tmp)
            for row in native_aliases():
                out=dir/row['slug']
                factory.prepare(row['slug'],out)
                routes=json.loads((out/'_routes.json').read_text())
                self.assertNotIn('/*',routes['include'])
                code="""
import assert from 'node:assert/strict';
import fs from 'node:fs';
const [path, origin, ko, en]=process.argv.slice(1);
const source=fs.readFileSync(path,'utf8');
const {default:worker}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const assets={ASSETS:{fetch:()=>new Response('asset')}};
for(const [suffix,want] of [['',ko],['en/index.html',en],['ko/',ko]]) {
 const r=await worker.fetch(new Request(origin+suffix+'?a=1&b=%2B',{method:'HEAD'}),assets);
 assert.equal(r.status,301);assert.equal(r.headers.get('location'),want+'?a=1&b=%2B');
}
for(const [url,method] of [[ko,'GET'],[origin+'app.js','GET'],[origin,'POST'],[origin+'unknown','GET']]){
 assert.equal(await (await worker.fetch(new Request(url,{method}),assets)).text(),'asset');
}
"""
                subprocess.run(['node','--input-type=module','-e',code,str(out/'_worker.js'),row['old_url'],row['ko_url'],row['en_url']],check=True)
            independent=dir/'unmoved'
            factory.prepare('card-grading-lab',independent)
            self.assertNotIn('const {host,paths}=',(independent/'_worker.js').read_text())
