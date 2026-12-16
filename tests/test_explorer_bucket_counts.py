"""Regression for explorer result count units in both language editions."""

from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]

HARNESS = r"""
const assert = require('node:assert/strict');
const vm = require('node:vm');
const source = require('node:fs').readFileSync(0, 'utf8');
const start = source.indexOf('  function render() {');
const stop = source.indexOf("  document.getElementById('modetabs')", start);
assert.ok(start >= 0 && stop > start, 'explorer renderer not found');
const text = JSON.parse(process.argv[1]);
const els = {results: {querySelectorAll: () => []}, pager: {}, qcount: {}};
const groups = [{items:['fixture A','fixture B','fixture C']}, {items:['fixture D','fixture E']}];
const context = vm.createContext({
  document: {getElementById: id => els[id]},
  lensSel: {value: ''}, catSel: {value:'0'}, L: {totals:{nested:2005, uniqueWords:3164}, categories: Array(42)},
  mode: 'sources', page:1, PAGE_SIZE:60, bucketHtml: () => '', wordRow: () => '',
  filteredBuckets: () => ({list:groups,needle:''}),
  filteredWords: () => ({list:['fixture A','fixture B','fixture C'],needle:''})
});
vm.runInContext(source.slice(start, stop), context);
context.render();
assert.equal(els.qcount.textContent, text.buckets.replace('{total}', (2005).toLocaleString()));
assert.match(els.pager.innerHTML, /\b2\b/);
context.mode = 'words';
context.render();
assert.equal(els.qcount.textContent, text.words.replace('{total}', (3164).toLocaleString()));
"""


class ExplorerBucketCountsTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node is needed to exercise the browser renderer")
    def test_each_edition_counts_matching_buckets_and_preserves_lemma_counts(self):
        import json

        cases = [
            (
                "wiki/explorer.html",
                {"buckets": "5 of {total} source buckets match", "words": "3 of {total} lemmata shown"},
            ),
            (
                "wiki/ru/explorer.html",
                {"buckets": "найдено 5 из {total} категорий-источников", "words": "показано 3 из {total} лемм"},
            ),
        ]
        for path, expected in cases:
            with self.subTest(path=path):
                r = subprocess.run(
                    ["node", "-e", HARNESS, json.dumps(expected)],
                    input=(ROOT / path).read_text(encoding="utf-8"),
                    text=True, encoding="utf-8", capture_output=True, check=False,
                )
                self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
