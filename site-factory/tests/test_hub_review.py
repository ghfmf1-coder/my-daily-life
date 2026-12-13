import re
import sys
import tempfile
import unittest
from html import unescape
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from factory import prepare


class HubReview(unittest.TestCase):
    def test_public_journeys(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'build'
            prepare('toolbox-hub',out)
            descriptions=set()
            for en in (False,True):
                root=out/'en' if en else out
                home='https://abreda.com/'+('en/' if en else '')
                for path in root.glob('tools/*/index.html'):
                    page=path.read_text()
                    self.assertEqual(page.count('class="ab-nav"'),1,path)
                    self.assertIn('href="'+home+'">ABREDA</a>',page,path)
                    if en:
                        self.assertNotIn('href="https://abreda.com/"',page,path)
                for path in root.glob('blog/*/index.html'):
                    page=path.read_text()
                    for url in re.findall(r'data-guide-tool href="([^"]+)"',page):
                        self.assertTrue(url.startswith('/en/tools/' if en else '/tools/'),path)
                        self.assertTrue((out/url.strip('/')/'index.html').is_file(),url)
                gmail=(root/'blog/gmail-large-attachment-drive-link/index.html').read_text()
                self.assertIn('tools/image-compress-lab/',gmail)
                self.assertIn('tools/pdf-compressor/',gmail)
                for pattern in ('blog/*/index.html','tools/*/index.html'):
                    for path in root.glob(pattern):
                        desc=unescape(re.search('<meta name="description" content="([^"]+)"',path.read_text())[1])
                        self.assertNotIn(desc,descriptions,path)
                        descriptions.add(desc)
