"""The Russian affix search indexes the function labels visible on its cards."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")

FIXTURE = r"""
const assert = require('node:assert/strict');
const ISRU = true;
const T = { w_fn: { 'past passive participle': 'причастие прошедшего страдательного' } };
const W = { affixes: [
  ['ta', 'त', '', '', '', 'past passive participle', 'primary', '', []],
  ['ti', 'ति', '', '', '', 'abstract noun', 'secondary', '', []],
] };
const groupSel = { value: '' };
let currentQuery;
const document = { getElementById() { return { value: currentQuery }; } };
"""

ASSERTIONS = r"""
assert.deepEqual(search('причастие прошедшего страдательного'), ['ta']);
assert.deepEqual(search('  ПРОШЕДШЕГО  '), ['ta']);
assert.deepEqual(search('past passive participle'), ['ta']);
assert.deepEqual(search('abstract noun'), ['ti']);
assert.deepEqual(search('причастие', 'secondary'), []);
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class RussianWordFormationSearchTest(unittest.TestCase):
    def test_russian_function_is_searchable_alongside_its_source_function(self):
        page = (ROOT / "wiki/ru/wordformation.html").read_text(encoding="utf-8")
        start = page.index("  function tr(")
        translate = page[start:page.index("\n", start)]
        start = page.index("  function render()")
        start = page.index("    var q = ", start)
        normalize_query = page[start:page.index("\n", start)]
        start = page.index("      var list = W.affixes.filter(")
        end = page.index("      count.textContent", start)
        search_affix = page[start:end]
        code = "\n".join((
            FIXTURE,
            translate,
            "function search(query, group = '') { currentQuery = query; groupSel.value = group;",
            normalize_query,
            search_affix,
            "return list.map((a) => a[0]); }",
            ASSERTIONS,
        ))
        result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
