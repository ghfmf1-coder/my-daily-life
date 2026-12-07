import pathlib, subprocess, unittest, json, hashlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
class PaydayChecksumReceipts(unittest.TestCase):
    def run_app(self,slug,v,lang='en'):
        code="const a=require(process.argv[1]); const v=JSON.parse(process.argv[2]); if(v.fileText!==undefined)v.file=new Blob([v.fileText]); Promise.resolve(a.compute(v,process.argv[3])).then(r=>console.log(JSON.stringify(r))).catch(e=>{console.error(e);process.exitCode=1})"
        return json.loads(subprocess.check_output(['node','-e',code,str(ROOT/'sites'/slug/'public'/'app.js'),json.dumps(v),lang],text=True))
    def test_paydays(self):
        r=self.run_app('payday-schedule-calendar',{'first':'2027-01-31','cycle':'monthly','count':'3'})
        self.assertEqual(r['rows'],['2027-01-31','2027-02-28','2027-03-31'])
    def test_compare(self):
        r=self.run_app('spreadsheet-keyed-row-compare',{'before':'id\\tname\\nA\\tOne\\nB\\tTwo'.replace('\\t','\t').replace('\\n','\n'),'after':'id\\tname\\nC\\tThree\\nA\\tChanged'.replace('\\t','\t').replace('\\n','\n')})
        self.assertEqual(r['added'],['C']); self.assertEqual(r['removed'],['B']); self.assertEqual(r['changed'],[{'id':'A','cols':['name']}])
    def test_checksum(self):
        expected=hashlib.sha256(b'hello').hexdigest()
        r=self.run_app('sha256-file-checksum-verifier',{'fileText':'hello','expected':expected})
        self.assertTrue(r['match']); self.assertEqual(r['hash'],expected)
    def test_receipts(self):
        r=self.run_app('expense-receipt-category-ledger',{'records':'2026-12-07\tSupplies\tStore\t12.50\t2.00'})
        self.assertEqual(r['net'],'1050')
    def test_paystub(self):
        r=self.run_app('paystub-net-payment-reconciliation',{'gross':'1000.00','tax':'100','insurance':'50','other':'10','reimbursement':'20','deposit':'860'})
        self.assertEqual(r['net'],'86000');self.assertEqual(r['difference'],'0')

