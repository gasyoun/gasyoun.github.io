"""Keep the shared glossary reachable while switching Translit editions."""
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from urllib.parse import urljoin


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
PAGES = {
    "en": ("wiki/translit.html", "https://gasyoun.github.io/wiki/translit.html", "ru"),
    "ru": ("wiki/ru/translit.html", "https://gasyoun.github.io/wiki/ru/translit.html", "en"),
}


class Controls(HTMLParser):
    def __init__(self, language):
        super().__init__()
        self.language = language
        self.links = []
        self.glossaries = 0
        self.scripts = []
        self.script = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if attributes.get("id") == "glossary":
            self.glossaries += 1
        if tag == "a" and attributes.get("hreflang") == self.language:
            self.links.append(attributes)
        if tag == "script":
            self.script = []

    def handle_data(self, text):
        if self.script is not None:
            self.script.append(text)

    def handle_endtag(self, tag):
        if tag == "script" and self.script is not None:
            self.scripts.append("".join(self.script))
            self.script = None


BROWSER_CONTRACT = r"""
const assert = require('node:assert/strict');
const vm = require('node:vm');
const pages = JSON.parse(process.argv[1]);

function open(edition, url) {
  const page = pages[edition];
  const location = new URL(url);
  const events = {};
  let href = page.href;
  const link = {
    getAttribute: (name) => { assert.equal(name, 'href'); return href; },
    setAttribute: (name, value) => { assert.equal(name, 'href'); href = value; },
  };
  vm.runInNewContext(page.sync, {
    document: {
      querySelector(selector) {
        assert.equal(selector, '.langsw a[hreflang]');
        return link;
      },
    },
    window: {
      location,
      addEventListener(event, handler) {
        assert.equal(event, 'hashchange');
        events[event] = handler;
      },
    },
  });

  return {
    target() { return new URL(href, location).href; },
    setHash(hash) { location.hash = hash; events.hashchange(); },
  };
}

const en = pages.en.url;
const ru = pages.ru.url;
const fromEnglishGlossary = open('en', en + '#glossary').target();
assert.equal(fromEnglishGlossary, ru + '#glossary');
assert.equal(open('ru', fromEnglishGlossary).target(), en + '#glossary');

for (const [language, own, other] of [['en', en, ru], ['ru', ru, en]]) {
  const tab = open(language, own);
  assert.equal(tab.target(), other, 'plain edition links do not force a glossary hash');
  tab.setHash('#glossary');
  assert.equal(tab.target(), other + '#glossary', 'copy/new-tab uses the updated native href');
  tab.setHash('#guna');
  assert.equal(tab.target(), other, 'do not copy unrelated fragments');
  tab.setHash('#glossary');
  tab.setHash('');
  assert.equal(tab.target(), other, 'a removed hash restores the plain target');
}
"""


class TranslitEditionNavigationTest(unittest.TestCase):
    def read_pages(self):
        output = {}
        for edition, (filename, url, alternate) in PAGES.items():
            parser = Controls(alternate)
            parser.feed((ROOT / filename).read_text(encoding="utf-8"))
            self.assertEqual(parser.glossaries, 1, edition)
            self.assertEqual(len(parser.links), 1, edition)
            link = parser.links[0]
            self.assertNotIn("onclick", link)
            self.assertNotIn("role", link)
            output[edition] = {
                "href": link["href"],
                "url": url,
                "sync": next((s for s in parser.scripts if "function syncGlossaryLink" in s), ""),
            }
        return output

    def test_static_edition_links_are_native_and_reciprocal(self):
        pages = self.read_pages()
        for edition, alternate in (("en", "ru"), ("ru", "en")):
            with self.subTest(edition=edition):
                self.assertEqual(urljoin(pages[edition]["url"], pages[edition]["href"]),
                                 pages[alternate]["url"])

    @unittest.skipUnless(NODE, "Node.js is required to exercise native href synchronization")
    def test_glossary_fragment_survives_switching_both_ways(self):
        pages = self.read_pages()
        for edition, page in pages.items():
            self.assertTrue(page["sync"], f"{edition} glossary link synchronization is missing")
        result = subprocess.run([NODE, "-e", BROWSER_CONTRACT, json.dumps(pages)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
