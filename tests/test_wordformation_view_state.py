"""Native Word formation mode buttons report the mode used by the shared results."""
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import unittest


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
EDITIONS = ("wiki/wordformation.html", "wiki/ru/wordformation.html")


class ModeButtons(HTMLParser):
    def __init__(self):
        super().__init__()
        self.buttons = []
        self.depth = 0

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id") == "viewtabs":
            self.depth = 1
        elif self.depth:
            self.depth += 1
            if tag == "button":
                self.buttons.append(attributes)

    def handle_endtag(self, tag):
        if self.depth:
            self.depth -= 1


FIXTURE = r"""
const assert = require('node:assert/strict');
const esc = (value) => String(value ?? '');
const fix = (_, values) => JSON.stringify(values);
const link = (_, title) => esc(title);
const S = {};
const T = new Proxy({
  w_group: {}, w_struct: {}, w_kind: {},
  w_fn: { 'past passive participle': 'причастие прошедшего страдательного' },
}, { get: (obj, key) => obj[key] ?? key });
const W = {
  groups: [['primary'], ['secondary']],
  affixes: [
    ['ta', 'त', 'ta-id', 'ta-name', 'kṛt', 'past passive participle', 'primary', 1, []],
    ['ti', 'ति', 'ti-id', 'ti-name', 'kṛt', 'abstract noun', 'secondary', 1, []],
  ],
  samasa: [
    ['class-a', 'alpha-class', 'A', 'A', [['fa', 'alpha-family', [['a', 'A', 'a']]]]],
    ['class-b', 'beta-class', 'B', 'B', [['fb', 'beta-family', [['b', 'B', 'b']]]]],
  ],
  compoundMembers: [['stem-one', 3, 1], ['stem-two', 1, 2]],
  compoundSamples: [['s1', 'sample-one', ['stem-one']], ['s2', 'sample-two', ['stem-two']]],
  totals: { affixes: 2, samasaClasses: 2, compoundMembers: 2, compoundSamples: 2 },
};
const events = {};
const elements = {
  group: { value: '', style: {}, addEventListener: (name, f) => { events[name] = f; } },
  q: { value: '', addEventListener: (name, f) => { events[name] = f; } },
  qcount: {},
  results: {},
};
const buttons = markup.map((attributes) => {
  assert.equal(attributes.type, 'button');
  assert.equal(attributes.role, undefined);
  let on = attributes.class.split(' ').includes('on');
  return {
    getAttribute: (key) => attributes[key] ?? null,
    setAttribute: (key, value) => { attributes[key] = String(value); },
    isOn: () => on,
    classList: { toggle: (key, value) => { assert.equal(key, 'on'); on = value; } },
  };
});
elements.viewtabs = {
  addEventListener: (name, f) => { events[name] = f; },
  querySelectorAll: (selector) => { assert.equal(selector, '.tab'); return buttons; },
};
const document = { getElementById: (id) => elements[id] };
"""

ASSERTIONS = r"""
const states = [];
function observe(mode, groupVisible) {
  assert.equal(elements.group.style.display !== 'none', groupVisible);
  assert.deepEqual(
    buttons.filter((b) => b.isOn()).map((b) => b.getAttribute('data-view')),
    [mode]
  );
  states.push([mode, buttons.map((b) => [
    b.getAttribute('data-view'), b.getAttribute('aria-pressed'),
  ])]);
}
function select(mode) {
  const button = buttons.find((b) => b.getAttribute('data-view') === mode);
  assert.ok(button);
  events.click.call(elements.viewtabs, { target: { closest: (selector) => {
    assert.equal(selector, '.tab');
    return button;
  } } });
  assert.equal(elements.q.value, '');
}
function search(value) { elements.q.value = value; events.input(); }
function has(text) { assert.ok(elements.results.innerHTML.includes(text), text); }
function lacks(text) { assert.ok(!elements.results.innerHTML.includes(text), text); }

observe('affixes', true);
has('ta-name');
has('ti-name');
elements.group.value = 'primary';
events.change();
has('ta-name');
lacks('ti-name');
search(ISRU ? 'причастие прошедшего страдательного' : 'past passive participle');
has('ta-name');

select('samasa');
observe('samasa', false);
has('alpha-class');
has('beta-class');
search('beta-family');
lacks('alpha-class');
has('beta-class');

select('compounds');
observe('compounds', false);
has('stem-one');
has('stem-two');
search('stem-one');
has('sample-one');
lacks('sample-two');
lacks('stem-two');

select('affixes');
observe('affixes', true);
assert.equal(elements.group.value, 'primary');
has('ta-name');
lacks('ti-name');

for (const [mode, observed] of states) {
  const expected = ['affixes', 'samasa', 'compounds'].map(
    (key) => [key, String(key === mode)]
  );
  assert.deepEqual(observed, expected, mode + ' pressed state');
}
"""


@unittest.skipUnless(NODE, "Node.js is required to exercise the inline JavaScript")
class WordFormationViewStateTest(unittest.TestCase):
    def test_native_mode_state_follows_the_real_filters_in_both_editions(self):
        for path in EDITIONS:
            with self.subTest(path=path):
                source = (ROOT / path).read_text(encoding="utf-8")
                parser = ModeButtons()
                parser.feed(source)
                self.assertEqual(len(parser.buttons), 3)
                start = source.index("  function tr(")
                translate = source[start:source.index("\n", start)]
                start = source.index("  var view = 'affixes'")
                end = source.index("  document.getElementById('notelist')", start)
                code = "\n".join((
                    "const ISRU = " + json.dumps("/ru/" in path) + ";",
                    "const markup = " + json.dumps(parser.buttons) + ";",
                    FIXTURE, translate, source[start:end], ASSERTIONS,
                ))
                result = subprocess.run([NODE, "-e", code], capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
