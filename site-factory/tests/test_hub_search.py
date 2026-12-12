"""Check the real public build, including generated blog and migrated tool pages."""
import re
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import factory


class HubSearch(unittest.TestCase):
    def test_public_urls(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / 'hub'
            factory.prepare('toolbox-hub', root)
            config, _ = factory.read_site('toolbox-hub')
            urls = [n.text for n in ElementTree.parse(root / 'sitemap.xml').iterfind('.//{*}loc')]
            self.assertTrue(urls)
            self.assertEqual(len(urls), len(set(urls)))
            for url in urls:
                with self.subTest(url=url):
                    path = urlsplit(url).path
                    file = root / path.lstrip('/')
                    file = file / 'index.html' if file.is_dir() else file.with_suffix('.html')
                    head = file.read_text().split('</head>')[0]
                    self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)"', head), [url])
                    self.assertNotIn('noindex', head)
                    if config.get('ga4_collection_enabled'):
                        self.assertEqual(head.count('src="/toolbox-ga4.js"'), 1)
                        self.assertEqual(head.count('data-measurement-id="'+config['ga4_measurement_id']+'"'), 1)
                    if '/tools/' in path:
                        desc = re.search(r'<meta name="description" content="([^"]+)"', head)
                        self.assertGreaterEqual(len(desc[1].strip()), 45)
            for lang in ('', 'en/'):
                report = (root / lang / 'tools/detail-image-review/index.html').read_text()
                self.assertIn('20,000', report)
                self.assertIn('/'+lang+'tools/image-compress-lab/', report)
                for source, destination in [
                    ('csv-column-extractor', 'csv-file-splitter'),
                    ('csv-empty-row-remover', 'csv-file-splitter'),
                    ('image-compress-lab', 'detail-image-review'),
                    ('pdf-page-workshop', 'pdf-compressor'),
                ]:
                    content = (root / lang / 'tools' / source / 'index.html').read_text()
                    self.assertIn('/'+lang+'tools/'+destination+'/', content)
                    self.assertIn('https://abreda.com/'+lang+'tools/'+destination+'/', urls)
