import json, pathlib, subprocess, unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class TaxRentalChecklistTools(unittest.TestCase):
    def run_app(self,slug,values,lang='en'):
        code="const a=require(process.argv[1]); console.log(JSON.stringify(a.compute(JSON.parse(process.argv[2]),process.argv[3])))"
        return json.loads(subprocess.check_output(['node','-e',code,str(ROOT/'sites'/slug/'public'/'app.js'),json.dumps(values),lang],text=True))
    def test_checklist(self):
        r=self.run_app('tax-filing-document-checklist',{'need0':'on','need1':'on','got0':'on'})
        self.assertEqual((r['required'],r['missing']),(2,1))
    def test_balance(self):
        self.assertEqual(self.run_app('tax-settlement-balance-calculator',{'tax':'100.25','payments':'120.50','special':'0'})['balance'],'2025')
        self.assertEqual(self.run_app('tax-settlement-balance-calculator',{'tax':'100','payments':'80','special':'0'},'ko')['balance'],'-20')
    def test_rental(self):
        r=self.run_app('rental-deposit-rent-cost-comparison',{'depositA':'12000','rentA':'100','feeA':'0','depositB':'0','rentB':'200','feeB':'0','rate':'5','months':'12'})
        self.assertEqual(r['A']['total'],1800)
        self.assertEqual(r['B']['total'],2400)

