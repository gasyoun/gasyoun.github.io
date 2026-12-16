"""The Timeline declares its selected track while showing the matching layers."""
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITIONS = ("wiki/timeline.html", "wiki/ru/timeline.html")

STUB = r"""
const assert = require('node:assert/strict');
const esc = String;
const T = '';
const STAGES = ['in', 'in', 'in', 'in', 'build', 'build', 'build', 'loan', 'loan', 'uncertain']
  .map((track) => ({
    track, step: 'Step', title: 'Title', when: 'Date', desc: 'Description', count: 1,
    unit: 'words', url: '#fixture', samples: [], links: [],
  }));
let click;
let buttons;
const els = {
  trackcount: {},
  timeline: {},
  tracktabs: {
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
    addEventListener(event, handler) { assert.equal(event, 'click'); click = handler; },
    querySelectorAll(selector) { assert.equal(selector, '.tab'); return buttons; },
  },
};
const document = { getElementById: (id) => els[id] };
"""

ASSERTIONS = r"""
function check(track, expectedLayerCount) {
  assert.equal(buttons.length, 5);
  for (const b of buttons) {
    const selected = b.getAttribute('data-t') === track;
    assert.equal(b.isSelected(), selected);
    assert.equal(b.getAttribute('aria-pressed'), String(selected));
  }
  assert.equal([...els.timeline.innerHTML.matchAll(/class="era /g)].length, expectedLayerCount);
}
function select(track) {
  const button = buttons.find((b) => b.getAttribute('data-t') === track);
  click.call(els.tracktabs, { target: { closest: () => button } });
}
check('all', 10);
select('in');
check('in', 4);
select('loan');
check('loan', 2);
select('all');
check('all', 10);
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class TimelineTrackStateTest(unittest.TestCase):
    def test_pressed_state_and_visible_layers_across_tracks(self):
        for path in EDITIONS:
            with self.subTest(path=path):
                html = (ROOT / path).read_text(encoding="utf-8")
                start = html.index("  var TRACKS = ")
                end = html.index("\n  // Teaching-note links", start)
                code = "\n".join((STUB, html[start:end], ASSERTIONS))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
