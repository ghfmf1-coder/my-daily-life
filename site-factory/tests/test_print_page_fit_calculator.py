import subprocess
import unittest
from pathlib import Path

class PrintPageFitTests(unittest.TestCase):
    def test_geometry_and_invalid_margins(self):
        app = Path(__file__).resolve().parents[1] / "sites" / "print-page-fit-calculator" / "public" / "app.js"
        script = """
const assert=require('node:assert/strict');
const {compute}=require(process.argv[1]);
const v={unit:'mm',width:297,height:420,paper:'a4',orientation:'portrait',left:5,right:5,top:5,bottom:5,enlarge:'no'};
const r=compute(v);
assert.equal(r.scale,67.34);
assert.equal(r.fits,false);
assert.ok(r.ow<=r.w && r.oh<=r.h);
assert.equal(compute({...v,width:100,height:100}).scale,100);
assert.equal(compute({...v,unit:'in',width:8.5,height:11,paper:'letter',left:0,right:0,top:0,bottom:0}).scale,100);
assert.throws(()=>compute({...v,left:210}));
assert.throws(()=>compute({...v,width:''}));
"""
        subprocess.run(["node", "-e", script, str(app)], check=True, capture_output=True, text=True)

