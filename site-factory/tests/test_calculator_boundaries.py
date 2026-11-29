"""Check exact whole-unit boundaries in both versions of the material calculators."""
import json
import re
import subprocess
import unittest
from pathlib import Path

SITES = Path(__file__).resolve().parents[1] / 'sites'
CASES = {
    'tile-quantity-calculator': [([1, 10, 10, 10], 110), ([1.0001, 10, 10, 10], 111)],
    'wallpaper-roll-calculator': [([1.2, 0.8, 0.4, 2.4], 1), ([1.2, 0.8001, 0.4, 2.4], 2)],
}

class WholeCountTests(unittest.TestCase):
    def test_round_integer_counts_without_hiding_fractional_material(self):
        runner = """
const [source, cases] = JSON.parse(process.argv[1]);
let submit;
const result = {};
const form = {addEventListener(type, listener) { if (type === 'submit') submit = listener; }};
global.document = {getElementById(id) { return id === 'calc' ? form : result; }};
require('node:vm').runInThisContext(source);
for (const [inputs, count] of cases) {
  submit({preventDefault() {}, target: {querySelectorAll: () => inputs.map(valueAsNumber => ({valueAsNumber}))}});
  require('node:assert/strict').equal(Number(result.textContent.split(':').at(-1).trim()), count);
}
"""
        for slug, cases in CASES.items():
            for relative in ('index.html', 'en/index.html'):
                with self.subTest(slug=slug, page=relative):
                    html = (SITES / slug / 'public' / relative).read_text(encoding='utf-8')
                    source = re.search(r'<script>(.*?)</script>', html, re.S).group(1)
                    result = subprocess.run(['node', '-e', runner, json.dumps([source, cases])],
                                            text=True, capture_output=True)
                    self.assertEqual(result.returncode, 0, result.stderr)
