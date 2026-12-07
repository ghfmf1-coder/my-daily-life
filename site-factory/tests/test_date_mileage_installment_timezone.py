import subprocess,sys,unittest
from pathlib import Path
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import validate_site,prepare
class NewUtilityTests(unittest.TestCase):
    def run_node(self,slug,code):
        app=ROOT/'sites'/slug/'public/app.js'
        subprocess.run(['node','--check',str(app)],check=True,capture_output=True)
        subprocess.run(['node','-e',code,str(app)],check=True,capture_output=True)
    def test_dates(self):
        self.run_node('date-column-format-converter',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
a.equal(compute({dates:'29/02/2028\n\n03/04/2026',order:'DMY',target:'MDY'}).text,'02/29/2028\n\n04/03/2026');
a.throws(()=>compute({dates:'29/02/2026',order:'DMY',target:'YMD'}));
a.throws(()=>compute({dates:'01/02/26',order:'MDY',target:'YMD'}));
""")
    def test_installment(self):
        self.run_node('installment-payment-cost-calculator',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
const v={amount:'120000',upfront:'0',count:'3',mode:'balance',rate:'12',fee:'0'};
a.equal(compute(v,'ko').fees,2400);a.equal(compute(v,'ko').total,122400);
a.equal(compute({...v,amount:'100.01',count:'4',mode:'fixed',fee:'2.50'}).total,11001);
a.throws(()=>compute({...v,upfront:'120001'},'ko'));
""")
    def test_mileage(self):
        self.run_node('business-mileage-log-generator',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
const trips='2026-12-07\t100\t120.25\tbusiness\tClient\tMeeting\n2026-12-07\t120.25\t125\tpersonal\tShop\t=1+1';
const r=compute({unit:'mi',trips});
a.equal(r.sum.business,2025);a.equal(r.sum.personal,475);a.ok(r.csv.includes("'=1+1"));
a.throws(()=>compute({unit:'mi',trips:trips+'\n2026-12-07\t110\t115\tbusiness\tOffice\tMeeting'}));
""")
    def test_timezone(self):
        self.run_node('meeting-time-zone-planner',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
const line=(s)=>compute({utc:s}).text.split('\n').find(x=>x.startsWith('New York'));
a.match(line('2026-01-15T15:00'),/10:00.*GMT-5/);
a.match(line('2026-07-15T15:00'),/11:00.*GMT-4/);
a.throws(()=>compute({utc:'2026-02-30T15:00'}));
""")
    def test_hub_routes(self):
        pairs=[('date-column-format-converter','convert-date-column-without-swapping-month-day'),('installment-payment-cost-calculator','compare-installment-payment-fees'),('business-mileage-log-generator','create-vehicle-mileage-log'),('meeting-time-zone-planner','schedule-meetings-across-time-zones')]
        for slug,_ in pairs:validate_site(slug)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';prepare('toolbox-hub',out)
            xml=(out/'sitemap.xml').read_text()
            for slug,blog in pairs:
                for prefix in ('','en/'):
                    self.assertTrue((out/prefix/'tools'/slug/'index.html').is_file())
                    guide=out/prefix/'blog'/blog/'index.html'
                    self.assertTrue(guide.is_file())
                    self.assertIn('https://abreda.com/'+prefix+'tools/'+slug+'/',xml)
                    self.assertIn('https://abreda.com/'+prefix+'tools/'+slug+'/',guide.read_text())

