import json, subprocess, sys, unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import validate_site,prepare
class ProratedRentTest(unittest.TestCase):
    def test_core_and_invalid_dates(self):
        path=ROOT/'sites/prorated-rent-calculator/public/app.js'
        code=r'''
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
function value(v,lang='en'){return compute(v,lang)[3][1];}
a.equal(value({amount:'1500',start:'2028-02-15',end:'2028-02-29',basis:'actual'}),'$775.86');
a.equal(value({amount:'1500',start:'2028-02-15',end:'2028-02-29',basis:'fixed30'}),'$750.00');
a.equal(value({amount:'1500',start:'2026-01-01',end:'2026-01-31',basis:'fixed30'}),'$1,500.00');
a.equal(value({amount:'310000',start:'2026-01-31',end:'2026-01-31',basis:'actual'},'ko'),'₩10,000');
for(const changes of [{start:'2026-02-30'},{end:'2026-02-01'},{end:'2025-12-31'},{amount:'-1'},{amount:'1.999'},{basis:'unknown'}]){
 a.throws(()=>compute({...{amount:'1500',start:'2026-01-15',end:'2026-01-31',basis:'actual'},...changes}));
}
'''
        subprocess.run(['node','--check',str(path)],check=True,capture_output=True)
        subprocess.run(['node','-e',code,str(path)],check=True,capture_output=True)
    def test_hub_registration(self):
        validate_site('prorated-rent-calculator')
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub'
            prepare('toolbox-hub',out)
            sitemap=(out/'sitemap.xml').read_text()
            for prefix in ('','en/'):
                app=out/prefix/'tools/prorated-rent-calculator/index.html'
                guide=out/prefix/'blog/calculate-rent-for-partial-month/index.html'
                self.assertTrue(app.is_file())
                self.assertTrue(guide.is_file())
                self.assertIn('https://abreda.com/'+prefix+'tools/prorated-rent-calculator/',sitemap)
                self.assertIn('https://abreda.com/'+prefix+'blog/calculate-rent-for-partial-month/',sitemap)
                self.assertIn('https://abreda.com/'+prefix+'tools/prorated-rent-calculator/',guide.read_text())
