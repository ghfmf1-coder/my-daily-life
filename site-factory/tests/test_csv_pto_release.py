import subprocess,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import validate_site,prepare

class CsvPtoReleaseTest(unittest.TestCase):
    def run_node(self,slug,code):
        path=ROOT/'sites'/slug/'public/app.js'
        subprocess.run(['node','--check',str(path)],check=True,capture_output=True)
        subprocess.run(['node','-e',code,str(path)],check=True,capture_output=True)

    def test_csv_core(self):
        self.run_node('csv-file-splitter',r'''
const a=require('node:assert/strict'),{splitCsv}=require(process.argv[1]);
const input='id,note\r\n001,"a,b"\r\n002,"line one\nline two"\r\n003,"a""b"\r\n';
const v=splitCsv(input,2,true,true);
a.equal(v.rows,3);a.equal(v.files.length,2);
a.equal(v.files[0].count,2);a.equal(v.files[0].text,'\ufeffid,note\r\n001,"a,b"\r\n002,"line one\nline two"\r\n');
a.equal(v.files[1].text,'\ufeffid,note\r\n003,"a""b"\r\n');
a.equal(splitCsv('a,b\nc,d',1,false).files.length,2);
a.throws(()=>splitCsv('id,note\n1,"not closed',10));
a.throws(()=>splitCsv('id,note\n1,2,3',10));
a.throws(()=>splitCsv('id,note',10,true));
a.throws(()=>splitCsv('a\nb',0,false));
''')
    def test_pto_core(self):
        self.run_node('pto-accrual-calculator',r'''
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
const v={opening:'10.5',rate:'4.25',periods:'4',cap:'25',used:'8',perDay:'8'};
a.deepEqual(compute(v).map(r=>r[1]),[17,2.5,25,17,2.13]);
a.equal(compute({...v,cap:''})[3][1],19.5);
a.equal(compute({...v,used:'30'})[3][1],-5);
for(const patch of [{rate:'-1'},{perDay:'0'},{periods:'1.5'},{used:'1.999'}])a.throws(()=>compute({...v,...patch}));
''')
    def test_hub_paths(self):
        pairs=[('csv-file-splitter','split-large-csv-file-with-header'),('pto-accrual-calculator','calculate-remaining-paid-time-off')]
        for slug,_ in pairs:validate_site(slug)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';prepare('toolbox-hub',out)
            sitemap=(out/'sitemap.xml').read_text()
            for slug,guide in pairs:
                for prefix in ('','en/'):
                    app=out/prefix/'tools'/slug/'index.html'
                    article=out/prefix/'blog'/guide/'index.html'
                    self.assertTrue(app.exists())
                    self.assertTrue(article.exists())
                    self.assertIn('https://abreda.com/'+prefix+'tools/'+slug+'/',sitemap)
                    self.assertIn('https://abreda.com/'+prefix+'tools/'+slug+'/',article.read_text())
