import subprocess,sys,unittest,zipfile,io
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import validate_site,prepare
class InvoicePassportTimecardXlsx(unittest.TestCase):
    def node(self,slug,code):
        p=ROOT/'sites'/slug/'public/app.js'
        subprocess.run(['node','--check',str(p)],check=True,capture_output=True)
        return subprocess.run(['node','-e',code,str(p)],check=True,capture_output=True).stdout
    def test_tax(self):
        self.node('invoice-tax-breakdown-calculator',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
a.equal(compute({amount:'110000',exempt:'0',rate:'10',mode:'included'},'ko').tax,10000);
a.equal(compute({amount:'100.00',exempt:'10.00',rate:'8.875',mode:'add'}).total,11888);
a.throws(()=>compute({amount:'1',exempt:'0',rate:'51',mode:'add'}));
""")
    def test_photo(self):
        self.node('passport-photo-file-checker',r"""
const a=require('node:assert/strict'),{format,assess}=require(process.argv[1]);
a.equal(format(Uint8Array.from([255,216,255,224,0,0,0,0,0,0,0,0])),'jpeg');
a.equal(format(Uint8Array.from([137,80,78,71,13,10,26,10,0,0,0,0])),'png');
a.deepEqual(assess({type:'jpeg',size:500000,width:413,height:531,decoded:true},'ko'),{type:true,size:true,dimensions:true,decoded:true});
a.equal(assess({type:'jpeg',size:500001,width:413,height:531,decoded:true},'ko').size,false);
a.equal(assess({type:'png',size:54000,width:0,height:0,decoded:false},'en').size,true);
a.equal(assess({type:'jpeg',size:53999,decoded:true},'en').size,false);
""")
    def test_week(self):
        self.node('weekly-time-card-calculator',r"""
const a=require('node:assert/strict'),{compute}=require(process.argv[1]);
const v={week:'2026-12-07',rows:'2026-12-07 08:00 17:00 same 60\n2026-12-08 22:00 06:00 next 30'};
a.equal(compute(v).total,930);a.equal(compute(v).over,0);
a.throws(()=>compute({...v,rows:v.rows+'\n2026-12-09 05:00 07:00 same 0'}));
a.throws(()=>compute({...v,rows:'2026-12-13 22:00 06:00 next 0'}));
""")
    def test_xlsx_package(self):
        raw=self.node('csv-to-xlsx-text-converter',r"""
const a=require('node:assert/strict'),{parseCsv,build}=require(process.argv[1]);
const text='id,note,formula\r\n001,"two\nlines",=1+1\r\n002,"a""b",000123';
a.equal(parseCsv(text)[1][1],'two\nlines');
a.throws(()=>parseCsv('a,"not closed'));
process.stdout.write(Buffer.from(build(text).bytes));
""")
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertIsNone(z.testzip())
            for n in z.namelist(): ET.fromstring(z.read(n))
            root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            values=[x.text for x in root.findall('.//m:t',ns)]
            self.assertIn('001',values);self.assertIn('=1+1',values);self.assertIn('000123',values)
            self.assertFalse(root.findall('.//m:f',ns))
            self.assertTrue(all(x.get('t')=='inlineStr' for x in root.findall('.//m:c',ns)))
    def test_hub(self):
        pairs=[('invoice-tax-breakdown-calculator','calculate-tax-inclusive-invoice-amount'),('passport-photo-file-checker','check-online-passport-photo-file-requirements'),('weekly-time-card-calculator','calculate-weekly-work-hours-unpaid-breaks'),('csv-to-xlsx-text-converter','convert-csv-to-xlsx-preserve-leading-zeros')]
        for slug,_ in pairs:validate_site(slug)
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';prepare('toolbox-hub',out)
            xml=(out/'sitemap.xml').read_text()
            for slug,guide in pairs:
                for prefix in ('','en/'):
                    self.assertTrue((out/prefix/'tools'/slug/'index.html').exists())
                    self.assertTrue((out/prefix/'blog'/guide/'index.html').exists())
                    self.assertIn('https://abreda.com/'+prefix+'tools/'+slug+'/',xml)

