import json,subprocess,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import prepare
from editorial_audit import report
class QualityRound3(unittest.TestCase):
    def run_node(self,slug,code):
        path=ROOT/'sites'/slug/'public/app.js'
        subprocess.run(['node','--check',str(path)],check=True,capture_output=True)
        subprocess.run(['node','-e',code,str(path)],check=True,capture_output=True)
    def test_url_modes(self):
        self.run_node('url-component-codec',r"""
const {transform:t}=require(process.argv[1]),a=require('node:assert/strict');
const s='한글 a+b&c',e='%ED%95%9C%EA%B8%80%20a%2Bb%26c';
a.equal(t(s,'encode'),e);a.equal(t(e,'decode'),s);
a.equal(t('a+b','decode'),'a+b');a.equal(t('a+b','decode','form'),'a b');
a.equal(t('a b+c','encode','form'),'a+b%2Bc');a.equal(t('a+b%2Bc','decode','form'),'a b+c');
for(const bad of ['%ZZ','%E0%A4',''])a.throws(()=>t(bad,'decode'));
a.throws(()=>t('\ud800','encode','form'));
""")
    def test_business_days_custom_and_invalid(self):
        self.run_node('business-days-calculator',r"""
const {compute:c}=require(process.argv[1]),a=require('node:assert/strict');
const v={start:'2026-12-07',end:'2026-12-13',include:'yes',holidays:'2026-12-09\n2026-12-09\n2026-12-12'};
a.deepEqual(c(v).map(x=>x[1]),[5,1,4]);a.deepEqual(c({...v,weekend:'fri-sat'}).map(x=>x[1]),[5,1,4]);
a.deepEqual(c({...v,weekend:'sun'}).map(x=>x[1]),[6,2,4]);
for(const bad of [{end:'2026-12-06'},{include:'unknown'},{weekend:'unknown'},{holidays:'2026-02-30'}])a.throws(()=>c({...v,...bad}));
""")
    def test_reading_duration(self):
        self.run_node('reading-time-calculator',r"""
const {compute:c}=require(process.argv[1]),a=require('node:assert/strict');
a.equal(c(100,40).wholeHours,2);a.equal(c(100,40).remainingMinutes,30);
a.equal(c(0,40).minutes,0);a.equal(c(1,1000).subMinute,true);
for(const [p,r] of [[1,0],[-1,1],[.5,1],[1,Number.MIN_VALUE]])a.throws(()=>c(p,r));
""")
    def test_render_examples_and_existing_url(self):
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';prepare('toolbox-hub',out)
            for tool,blog in [('url-component-codec','guide-url-component-codec'),('business-days-calculator','business-days-between-dates'),('reading-time-calculator','reading-time-calculator-guide')]:
                fixture='/tools/'+tool+'/quality-example.txt'
                self.assertTrue((out/fixture.lstrip('/')).is_file())
                for prefix in ('','en/'):
                    self.assertIn(fixture,(out/prefix/'blog'/blog/'index.html').read_text())
                    html=(out/prefix/'tools'/tool/'index.html').read_text()
                    self.assertIn('id="qualityExample"',html)
                    if tool=='url-component-codec':
                        self.assertIn('id="encodeAction"',html)
                        self.assertIn('id="decodeAction"',html)
                        self.assertIn('id="useResult" disabled',html)
    def test_similarity_is_flag_not_certificate(self):
        d={'description':'same','problem':'same','alternative':'A very long repeated passage intended only as a test of the similarity review queue.','limits':'different limits','steps':[['heading','Another repeated statement long enough to trigger the manual review queue.']]}
        r=report([{'slug':s,'locales':['en'],'en':d} for s in ('first','second')])
        self.assertEqual(r['total'],2)
        self.assertEqual(r['flags']['cross_article_similarity_review'],2)
        self.assertTrue(all(x['originality_review']=='not certified' for x in r['rows']))
