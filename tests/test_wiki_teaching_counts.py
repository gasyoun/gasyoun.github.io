"""The bilingual teaching notes use snapshot subcategory counts and a safe fallback."""
from pathlib import Path
import json
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITIONS = {"en": "wiki/index.html", "ru": "wiki/ru/index.html"}
ROOT_URL = "https://en.wiktionary.org/wiki/Category:Sanskrit_terms_by_Proto-Indo-European_root"

PROGRAM = r"""
const assert = require('node:assert/strict');
const language = __LANGUAGE__;
const canonical = __ROOT_URL__;
const prefix = 'Sanskrit terms by Proto-Indo-European ';
function category(suffix, c) {
  return {name: prefix + suffix, c, url: 'https://example.test/' + suffix};
}
function run(snapshot, root, word, href) {
  const elements = {
    n5: {href: canonical},
    'pie-root-count': {textContent: ''},
    'pie-word-count': {textContent: ''},
  };
  const document = {getElementById: id => elements[id]};
  const window = {ETYMOLOGY: snapshot, WIKI_RU: {}};
  (function () {
__INLINE__
  })();
  assert.equal(elements['pie-root-count'].textContent, root);
  assert.equal(elements['pie-word-count'].textContent, word);
  assert.equal(elements.n5.href, href);
}
const rootUrl = 'https://example.test/root';
const label = language === 'ru'
  ? ['4', '12', '1', '21', '0', '2'].map(n => ' (подкатегорий: ' + n + ')')
  : [' (4 subcategories)', ' (12 subcategories)', ' (1 subcategory)',
     ' (21 subcategories)', ' (0 subcategories)', ' (2 subcategories)'];
run({categories: [category('root', 4), category('word', 12)]}, label[0], label[1], rootUrl);
run({categories: [category('word', 21), category('root', 1)]}, label[2], label[3], rootUrl);
run({categories: [category('root', 0)]}, label[4], '', rootUrl);
run({categories: [category('root'), category('word', '9')]}, '', '', rootUrl);
run({categories: [category('word', 2)]}, '', label[5], canonical);
run({categories: []}, '', '', canonical);
run(undefined, '', '', canonical);
"""


class WikiTeachingCountsTest(unittest.TestCase):
    def test_fallback_has_real_root_link_and_no_numeric_claim(self):
        for path in EDITIONS.values():
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                note = next(line for line in html.splitlines() if 'id="n5"' in line)
                self.assertIn(f'id="n5" href="{ROOT_URL}"', note)
                self.assertIn('<span id="pie-root-count"></span></a>', note)
                self.assertIn('<span id="pie-word-count"></span>', note)
                self.assertNotRegex(note.split('id="n5"', 1)[1], r"\d")

    @unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
    def test_counts_follow_the_same_category_rows(self):
        for language, path in EDITIONS.items():
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index("  var D = window.ETYMOLOGY")
                end = html.index("  document.getElementById('snapid')", start)
                code = (PROGRAM.replace("__LANGUAGE__", json.dumps(language))
                        .replace("__ROOT_URL__", json.dumps(ROOT_URL))
                        .replace("__INLINE__", html[start:end]))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
