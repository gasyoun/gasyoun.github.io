"""Regression for focus after the Dhātu inventory adds another page of rows."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITIONS = ("wiki/dhatu.html", "wiki/ru/dhatu.html")

STUB = r"""
const assert = require('node:assert/strict');
const SIZE = 60;
let page = 1;
let values = Array.from({ length: 130 }, (_, i) => i + 1);
let rows = [];
let button = null;
const body = { id: 'body' };
const query = { id: 'q' };
let active = query;
const T = new Proxy({}, { get: (_, prop) => String(prop) });
const R = { totals: { rows: values.length } };
const filtered = () => values;
const rowHtml = (id) => '<tr data-id="' + id + '"></tr>';
const fix = (_, data) => data.n + ' of ' + data.t;
const esc = (input) => input;
const document = { getElementById: (id) => ({ ...els, more: button }[id]) };
const els = {
  qcount: {},
  results: {
    set innerHTML(html) {
      rows = [...html.matchAll(/<tr data-id="(\d+)">/g)].map(([, id]) => ({
        id: Number(id),
        tabIndex: null,
        focus() { active = this; },
      }));
    },
    querySelectorAll(selector) {
      assert.equal(selector, 'tbody tr');
      return rows;
    },
  },
  pager: {
    set innerHTML(html) {
      if (button && active === button) active = body;
      button = null;
      if (html.includes('id="more"')) {
        button = {
          addEventListener(name, listener) { assert.equal(name, 'click'); this.activate = listener; },
        };
      }
    },
  },
};
function loadMore() {
  assert.ok(button);
  active = button;
  button.activate();
}
"""

ASSERTIONS = r"""
render();
assert.equal(rows.length, 60);
assert.equal(active, query, 'initial render must not steal focus');
loadMore();
assert.equal(rows.length, 120);
assert.equal(active.id, 61, 'resume at the first newly visible root');
assert.equal(active.tabIndex, -1);
loadMore();
assert.equal(rows.length, 130);
assert.equal(active.id, 121, 'focus still moves when the last More button is removed');
assert.equal(active.tabIndex, -1);
assert.equal(button, null);
active = query;
values = [];
page = 1;
render();
assert.equal(active, query, 'an empty search must leave focus in the search field');
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class DhatuLoadMoreFocusTest(unittest.TestCase):
    def test_load_more_resumes_at_the_first_new_row(self):
        for path in EDITIONS:
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index("  function render()")
                end = html.index("  ['q', 'filter', 'sort'].forEach(", start)
                code = "\n".join((STUB, html[start:end], ASSERTIONS))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
