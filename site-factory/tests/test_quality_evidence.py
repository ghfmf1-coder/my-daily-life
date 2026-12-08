"""Run the exact examples documented on ABREDA; distinguish code checks from human review."""
import subprocess,io,zipfile,unittest,json,sys
from pathlib import Path
from xml.etree import ElementTree as ET
from tempfile import TemporaryDirectory
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from factory import prepare

class QualityEvidenceTests(unittest.TestCase):
    def node(self,slug,script,fixture):
        p=ROOT/'sites'/slug/'public'
        subprocess.run(['node','--check',str(p/'app.js')],check=True,capture_output=True)
        return subprocess.run(['node','-e',script,str(p/'app.js'),str(p/fixture)],check=True,capture_output=True).stdout
    def test_xlsx_exact_documented_fixture(self):
        raw=self.node('csv-to-xlsx-text-converter',r"""
const a=require('node:assert/strict'),fs=require('node:fs'),{build}=require(process.argv[1]);
const r=build(fs.readFileSync(process.argv[2],'utf8'));a.equal(r.rows,3);a.equal(r.cells,9);
a.throws(()=>build('a,"unclosed'));
for(const c of ['\ufffe','\uffff','\ud800'])a.throws(()=>build('a,'+c));
const special=build('a,_x0008_,😀');a.equal(special.rows,1);
process.stdout.write(Buffer.from(r.bytes));
""",'quality-example.csv')
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            self.assertIsNone(z.testzip())
            for n in z.namelist():ET.fromstring(z.read(n))
            root=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
            ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
            cells={c.get('r'):(c.get('t'),c.find('m:is/m:t',ns).text) for c in root.findall('.//m:c',ns)}
            self.assertEqual(cells['A2'],('inlineStr','001'))
            self.assertEqual(cells['A3'],('inlineStr','000123'))
            self.assertEqual(cells['C3'],('inlineStr','=1+1'))
            self.assertEqual(cells['C2'],('inlineStr','first line\nsecond line'))
            self.assertFalse(root.findall('.//m:f',ns))
        special=self.node('csv-to-xlsx-text-converter',r"""
const {build}=require(process.argv[1]);
process.stdout.write(Buffer.from(build('a,_x0008_,😀').bytes));
""",'quality-example.csv')
        with zipfile.ZipFile(io.BytesIO(special)) as z:
            xml=z.read('xl/worksheets/sheet1.xml').decode()
            self.assertIn('_x005F_x0008_',xml)
            self.assertIn('😀',xml)
    def test_date_exact_documented_fixture(self):
        self.node('date-column-format-converter',r"""
const a=require('node:assert/strict'),fs=require('node:fs'),{compute}=require(process.argv[1]);
const v={dates:fs.readFileSync(process.argv[2],'utf8'),order:'DMY',target:'MDY'};
a.equal(compute(v).text,'02/29/2028\n\n04/03/2026');
a.throws(()=>compute({...v,dates:'29/02/2026'}));
a.throws(()=>compute({...v,dates:' \n '}));
""",'quality-example.txt')
    def test_shift_exact_documented_fixture(self):
        self.node('weekly-time-card-calculator',r"""
const a=require('node:assert/strict'),fs=require('node:fs'),{compute}=require(process.argv[1]);
const v={week:'2026-12-07',rows:fs.readFileSync(process.argv[2],'utf8')};
const r=compute(v);a.equal(r.total,930);a.match(r.text,/2026-12-07: 8h 0m/);a.match(r.text,/2026-12-08: 7h 30m/);
a.throws(()=>compute({...v,rows:v.rows+'\n2026-12-09 05:00 07:00 same 0'}));
a.throws(()=>compute({...v,rows:'2026-12-13 22:00 06:00 next 0'}));
""",'quality-example.txt')
    def test_fixtures_and_evidence_rendered(self):
        pairs=[('csv-to-xlsx-text-converter','convert-csv-to-xlsx-preserve-leading-zeros','csv'),('date-column-format-converter','convert-date-column-without-swapping-month-day','txt'),('weekly-time-card-calculator','calculate-weekly-work-hours-unpaid-breaks','txt')]
        with TemporaryDirectory() as tmp:
            out=Path(tmp)/'hub';prepare('toolbox-hub',out)
            for tool,blog,ext in pairs:
                fixture='/tools/'+tool+'/quality-example.'+ext
                self.assertTrue((out/fixture.strip('/')).is_file())
                for prefix in ('','en/'):
                    self.assertIn(fixture,(out/prefix/'blog'/blog/'index.html').read_text())
                    self.assertIn('id="qualityExample"',(out/prefix/'tools'/tool/'index.html').read_text())
