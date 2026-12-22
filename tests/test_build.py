import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class BundleTest(unittest.TestCase):
    def test_kit(self):
        with tempfile.TemporaryDirectory() as d:
            a, b, html, bundle = build.kit(Path(d))
            with zipfile.ZipFile(bundle) as z:
                self.assertEqual(set(z.namelist()), {"AutoBaoXiao/" + n for n in (a.name, b.name, html.name, "先读我.md")})
                self.assertIsNone(z.testzip())
                for item in (a, b, html):
                    self.assertEqual(z.read("AutoBaoXiao/" + item.name), item.read_bytes())
            self.assertNotIn("__ABX_", html.read_text(encoding="utf8"))

    def test_build_both(self):
        with tempfile.TemporaryDirectory() as d:
            for wb in (True, False):
                out = build.build(Path(d), wb)
                blob = out.read_bytes()
                self.assertEqual(build.build(Path(d), wb).read_bytes(), blob)
                with zipfile.ZipFile(out) as z:
                    files = set(z.namelist())
                    self.assertEqual(files, {"auto-baoxiao/" + f for f in build.payload(wb)})
                    self.assertFalse(any("/benchmark/" in f or "/private/" in f for f in files))
                    dest = Path(d) / ("wb" if wb else "std")
                    z.extractall(dest)
                cwd = dest / "auto-baoxiao"
                example = "templates/demo.json" if wb else "assets/demo.json"
                tested = subprocess.check_output([sys.executable, "-B", "scripts/audit.py", example], cwd=cwd)
                self.assertEqual(json.loads(tested)["已核材料对应申请分"], 70125)
                md = (cwd / "SKILL.md").read_text(encoding="utf-8")
                for key in ("description_zh", "description_en", "display_name", "display_name_en", "version", "author"):
                    self.assertEqual("\n" + key + ":" in md, wb)
                self.assertEqual(md.count("@references/"), len(build.GUIDES) if wb else 0)


if __name__ == "__main__":
    unittest.main()
