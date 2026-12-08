import json,re,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import prepare
from quality_reform import category_for
from quality_audit import audit

class QualityReformTests(unittest.TestCase):
    def test_catalogue_categories(self):
        self.assertEqual(category_for('csv-file-splitter'),'data')
        self.assertEqual(category_for('pdf-page-workshop'),'documents')
        self.assertEqual(category_for('tax-filing-document-checklist'),'finance')
        self.assertEqual(category_for('used-car-inspection'),'vehicle')
    def test_hub_ownership_and_public_inventory(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub'
            prepare('toolbox-hub',out)
            cfg=json.loads((ROOT/'ops/ads-config.json').read_text())
            self.assertFalse(cfg['enabled'])
            self.assertEqual((out/'ads.txt').read_text(),'google.com, '+cfg['publisherId']+', DIRECT, f08c47fec0942fa0\n')
            for home in ('index.html','en/index.html'):
                html=(out/home).read_text()
                self.assertIn('name="google-adsense-account" content="ca-'+cfg['publisherId']+'"',html)
                self.assertIn('class="quick-categories"',html)
                self.assertIn('data-category="finance"',html)
                loader_url='https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js'
                loader='<script async src="'+loader_url+'?client=ca-'+cfg['publisherId']+'" crossorigin="anonymous"></script>'
                self.assertTrue(cfg['reviewSnippetEnabled'])
                self.assertEqual(html.count(loader_url),1)
                self.assertIn(loader,re.search(r'<head\b[^>]*>(.*?)</head\s*>',html,flags=re.I|re.S).group(1))
            for page in out.rglob('*.html'):
                if page not in {out/'index.html',out/'en/index.html'}:
                    self.assertNotIn(loader_url,page.read_text())
            self.assertIn('noindex,follow',(out/'404.html').read_text())
            self.assertIn('id="editorial"',(out/'about/index.html').read_text())
            baseline=json.loads((ROOT/'ops/quality-freeze-baseline.json').read_text())
            report=audit(out,baseline)
            self.assertFalse(report['new_content_urls'])
            self.assertFalse(report['missing_baseline_urls'])
            self.assertFalse(report['duplicate_sitemap_urls'])
            self.assertTrue(all(r['human_review']=='unverified' for r in report['rows']))
