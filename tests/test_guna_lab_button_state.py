"""The Guṇa lab's native buttons expose the same grade row that they display."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITIONS = ("wiki/index.html", "wiki/ru/index.html")

STUB = r"""
const assert = require('node:assert/strict');
const esc = String;
const T = '';
const expected = [
  ['a / ā', 'a', 'ā'], ['i / ī', 'e', 'ai'], ['u / ū', 'o', 'au'],
  ['ṛ / ṝ', 'ar', 'ār'], ['ḷ', 'al', 'āl'],
];
const D = { grades: expected.map(([zero, guna, vrddhi]) => ({
  vowels: zero, zero, guna, vrddhi, root: 'root', rootIast: 'root', sandhi: 'note',
  gunaIast: guna, vrddhiIast: vrddhi, gunaWord: guna, vrddhiWord: vrddhi,
  rootUrl: '', gunaUrl: '', vrddhiUrl: '', gloss: 'gloss',
})) };
const R = {
  gradeLabel: ['zero', 'guna', 'vrddhi'], gradeNote: 'note',
  sandhi: expected.map(() => 'note'), gradeGloss: expected.map(() => 'gloss'),
};
let buttons;
let click;
const elements = {
  grades: {}, sandhi: {}, example: {},
  vbtns: {
    set innerHTML(html) {
      buttons = [...html.matchAll(/<button\s+([^>]+)>/g)].map(([, markup]) => {
        const attrs = Object.fromEntries(
          [...markup.matchAll(/([\w-]+)="([^"]*)"/g)].map(([, key, value]) => [key, value])
        );
        assert.equal(attrs.type, 'button');
        let selected = attrs.class.split(' ').includes('on');
        return {
          getAttribute: (key) => attrs[key] ?? null,
          setAttribute: (key, value) => { attrs[key] = String(value); },
          isSelected: () => selected,
          classList: { toggle: (name, on) => { assert.equal(name, 'on'); selected = on; } },
        };
      });
    },
    querySelectorAll(selector) { assert.equal(selector, '.vbtn'); return buttons; },
    addEventListener(event, handler) { assert.equal(event, 'click'); click = handler; },
  },
};
const document = { getElementById: (id) => elements[id] };
"""

ASSERTIONS = r"""
function check(i) {
  assert.equal(buttons.length, expected.length);
  for (const b of buttons) {
    const selected = Number(b.getAttribute('data-i')) === i;
    assert.equal(b.isSelected(), selected);
    assert.equal(b.getAttribute('aria-pressed'), String(selected));
  }
  assert.deepEqual(
    [...elements.grades.innerHTML.matchAll(/class="gv">([^<]*)/g)].map((m) => m[1]),
    expected[i]
  );
}
function activate(i) {
  const button = buttons.find((b) => Number(b.getAttribute('data-i')) === i);
  click.call(elements.vbtns, { target: { closest: (selector) => {
    assert.equal(selector, '.vbtn');
    return button;
  } } });
}
check(2);
activate(1);
check(1);
activate(3);
check(3);
activate(3);
check(3);
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class GunaLabButtonStateTest(unittest.TestCase):
    def test_pressed_state_follows_the_current_displayed_row(self):
        for path in EDITIONS:
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index("  var vb = document.getElementById('vbtns');")
                end = html.index("  var S = D.sourceLinks;", start)
                code = "\n".join((STUB, html[start:end], ASSERTIONS))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
