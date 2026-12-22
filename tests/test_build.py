import json
import os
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
                self.assertEqual(set(z.namelist()), {"AutoBaoXiao/" + n for n in (a.name, b.name, html.name, "先读我.md", build.NOTICE_NAME, build.WINDOWS_GUIDE)})
                self.assertIsNone(z.testzip())
                self.assertEqual(z.read("AutoBaoXiao/" + build.WINDOWS_GUIDE).decode(),
                                 build.render(build.payload()["references/windows.md"]))
                for item in (a, b, html):
                    self.assertEqual(z.read("AutoBaoXiao/" + item.name), item.read_bytes())
            self.assertNotIn("__ABX_", html.read_text(encoding="utf8"))

    def test_forwarded_notices(self):
        readme = (build.ROOT / "README.md").read_text(encoding="utf-8")
        body = readme.split("## 免责声明\n\n", 1)[1].split("\n\n## ", 1)[0]
        expected = "AutoBaoXiao · 免责声明\n\n" + body.replace("**", "") + "\n"
        self.assertIn("依法不得免除", expected)
        with tempfile.TemporaryDirectory() as d:
            standard, wb, _, kit = build.kit(Path(d))
            with zipfile.ZipFile(kit) as z:
                self.assertEqual(z.read("AutoBaoXiao/00-免责声明.txt").decode(), expected)
                self.assertIn("00-免责声明.txt", z.read("AutoBaoXiao/先读我.md").decode())
            for path, folder in [(standard, "assets"), (wb, "templates")]:
                with zipfile.ZipFile(path) as z:
                    notice = folder + "/disclaimer.txt"
                    self.assertEqual(z.read("auto-baoxiao/" + notice).decode(), expected)
                    entry = z.read("auto-baoxiao/SKILL.md").decode()
                    before = entry.split("## 每批怎么做", 1)[0]
                    for phrase in (notice, "单位允许", "逐笔复核", "未获明确确认", "虚构", "不授权"):
                        self.assertIn(phrase, before)
                    if path == wb:
                        self.assertIn(f'version: "{build.VERSION}"', entry)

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
                tested = subprocess.check_output([sys.executable, "-B", "scripts/audit.py", example], cwd=cwd, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                self.assertEqual(json.loads(tested)["已核材料对应申请分"], 70125)
                result = subprocess.check_output(
                    [sys.executable, "-B", "scripts/preflight.py", "--phone", "iphone",
                     "--available", "file", "--item", "A=phone", "--item", "B=file"],
                    cwd=cwd, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                self.assertEqual(json.loads(result)["本人集中处理"], ["A"])
                self.assertIn("windows.md", (cwd / "references/preflight.md").read_text(encoding="utf-8"))
                md = (cwd / "SKILL.md").read_text(encoding="utf-8")
                for key in ("description_zh", "description_en", "display_name", "display_name_en", "version", "author"):
                    self.assertEqual("\n" + key + ":" in md, wb)
                self.assertEqual(md.count("@references/"), len(build.GUIDES) if wb else 0)


if __name__ == "__main__":
    unittest.main()
