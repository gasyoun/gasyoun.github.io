"""Exercise the actual branch-button renderer and click handler in both editions."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITION_PATHS = ("wiki/cognates.html", "wiki/ru/cognates.html")

HARNESS = r"""
const assert = require('node:assert/strict');
const BRANCH = {
  Sanskrit: 'Indo-Iranian',
  Avestan: 'Indo-Iranian',
  'Proto-Indo-Iranian': 'Indo-Iranian',
  'Vedic Sanskrit': 'Indo-Iranian',
  'Ancient Greek': 'Hellenic',
  Latin: 'Italic',
  'Old English': 'Germanic',
  English: 'Germanic',
};
const branch = (key) => key;
let renders = 0;
const render = () => { renders++; };
let click;
let buttons;
const tabs = {
  set innerHTML(html) {
    buttons = [...html.matchAll(/<button\s+([^>]+)>/g)].map(([, markup]) => {
      const attrs = Object.fromEntries(
        [...markup.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, key, value]) => [key, value])
      );
      assert.equal(attrs.type, 'button');
      let active = attrs.class.split(' ').includes('on');
      return {
        getAttribute: (key) => attrs[key] ?? null,
        setAttribute: (key, value) => { attrs[key] = String(value); },
        isActive: () => active,
        classList: { toggle: (name, next) => { assert.equal(name, 'on'); active = next; } },
      };
    });
  },
  addEventListener(name, handler) { assert.equal(name, 'click'); click = handler; },
  querySelectorAll(selector) { assert.equal(selector, '.tab'); return buttons; },
};
const document = {
  getElementById(id) { assert.equal(id, 'branchtabs'); return tabs; },
};
"""

ASSERTIONS = r"""
function check(id, expectedColumns) {
  assert.equal(buttons.length, 5);
  for (const button of buttons) {
    const selected = button.getAttribute('data-b') === id;
    assert.equal(button.isActive(), selected);
    assert.equal(button.getAttribute('aria-pressed'), String(selected));
  }
  assert.deepEqual(Object.keys(BRANCH).filter(visible), expectedColumns);
}
function choose(id) {
  const button = buttons.find((item) => item.getAttribute('data-b') === id);
  click.call(tabs, { target: { closest: (selector) => {
    assert.equal(selector, '.tab');
    return button;
  } } });
}
check('all', Object.keys(BRANCH));
choose('Hellenic');
check('Hellenic', ['Ancient Greek']);
choose('Germanic');
check('Germanic', ['Old English', 'English']);
choose('all');
check('all', Object.keys(BRANCH));
assert.equal(renders, 3);
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class CognateBranchStateTest(unittest.TestCase):
    def test_branch_state_follows_visible_columns_in_both_editions(self):
        for path in EDITION_PATHS:
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index("  var branches = ")
                end = html.index("  document.getElementById('branchkey')", start)
                render_buttons = html[start:end]
                start = html.index("  function visible(")
                visible = html[start:html.index("\n", start)]
                start = html.index("  document.getElementById('branchtabs').addEventListener")
                end = html.index("  document.getElementById('q').addEventListener", start)
                attach_handler = html[start:end]
                shim = HARNESS
                if path == "wiki/cognates.html":
                    shim = shim.replace("const branch = (key) => key;\n", "")
                code = "\n".join((shim, render_buttons, visible, attach_handler, ASSERTIONS))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
