import sys,re,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from html import escape
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from search_titles import TITLES,patch_page
import factory
class SearchTitleTests(unittest.TestCase):
    def test_actual_hub_titles(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';factory.prepare('toolbox-hub',out)
            for slug,pair in TITLES.items():
                for lang,prefix in [('ko','tools'),('en','en/tools')]:
                    p=out/prefix/slug/'index.html'
                    if not p.is_file():continue
                    text=p.read_text();title=escape(pair[0 if lang=='ko' else 1])
                    self.assertIn('<title>'+title+' | ABREDA</title>',text,str(p))
                    self.assertRegex(text,r'<h1[^>]*>'+re.escape(title)+r'</h1>')
            home=(out/'index.html').read_text()
            self.assertIn('<h3>'+escape(TITLES['bulk-file-renamer'][0])+'</h3>',home)
            self.assertNotIn('파일명 일괄 정리왕',home)
