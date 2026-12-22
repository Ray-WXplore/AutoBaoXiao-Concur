import re
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from windows_guide import render


class Reader(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.tags, self.targets, self.links = [], [], []
        self.feed(page)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append(tag)
        for key, value in attrs:
            if key == "id":
                self.targets.append(value)
            if key == "href":
                self.links.append(value)


class WindowsGuideTest(unittest.TestCase):
    source = (ROOT / "skills/auto-baoxiao/references/windows.md").read_text(encoding="utf-8")

    def test_offline_navigation_and_instructions(self):
        page = render(self.source)
        self.assertEqual(page, render(self.source))
        scan = Reader(page)
        self.assertEqual(set(scan.targets), {"top", "start", *"ABHCDE"})
        self.assertEqual(len(scan.targets), len(set(scan.targets)))
        self.assertEqual({link[1:] for link in scan.links if link.startswith("#")}, set(scan.targets))
        self.assertEqual([link for link in scan.links if not link.startswith("#")],
                         re.findall(r"\]\((https://[^)]+)\)", self.source))
        self.assertNotIn("flowchart TD", page)
        self.assertIn("table", scan.tags)
        self.assertEqual(scan.tags.count("li"), len(re.findall(r"^(?:- |\d+\. )", self.source, re.M)))
        for prompt in re.findall(r"```text\n(.*?)\n```", self.source, re.S):
            self.assertIn(prompt, page)

    def test_device_choices_are_distinct_from_shortcuts(self):
        html = render(self.source)
        choices = html.split('<div class="devices">')[1].split("</div>")[0]
        self.assertEqual(Reader(choices).links, ["#A", "#B", "#H"])
        for label in ("安卓", "iPhone", "鸿蒙"):
            self.assertIn(label, choices)
        links = html.split('<div class="shortcuts">')[1].split("</div>")[0]
        self.assertEqual(Reader(links).links, ["#start", "#C", "#D", "#E"])
        harmony = html.split('<section id="H">')[1].split("</section>")[0]
        self.assertTrue({"#D", "#E"}.issubset(Reader(harmony).links))

    def test_inert_markup(self):
        page = render(self.source + '\n\n<a href="/file"><script>x</script></a> [unsafe](javascript:test)\n')
        scan = Reader(page)
        self.assertFalse(set(scan.tags) & {"script", "link", "iframe", "form", "img", "object"})
        self.assertTrue(all(link.startswith(("#", "https://")) for link in scan.links))
        self.assertIn("default-src 'none'", page)
        self.assertIn("&lt;script&gt;", page)

    def test_unclosed_prompt_fails_build(self):
        with self.assertRaises(ValueError):
            render(self.source + "\n\n```text\n")
