import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import build


class BundleTest(unittest.TestCase):
    def test_public_profile_must_stay_blank(self):
        rel = "assets/profile.json"
        blank = json.loads((build.SKILL / rel).read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d, patch.object(build, "SKILL", Path(d)), \
                patch.object(build, "FILES", [rel]):
            path = Path(d) / rel
            path.parent.mkdir()
            for update in ({"rules": [{"topic": "sample"}]}, {"scope": dict(blank["scope"], entity="demo")},
                           {"reviewed": "today"}, {"extra": "private"}):
                path.write_text(json.dumps(dict(blank, **update)), encoding="utf-8")
                for wb in (False, True):
                    with self.subTest(update=update, wb=wb), self.assertRaisesRegex(ValueError, "空白规则模板"):
                        build.payload(wb)

    def test_login_and_scope_are_packaged(self):
        login = "https://www.concursolutions.com/nui/signin"
        for name in ("README.md", "docs/start.md", "docs/usage.md"):
            self.assertIn("](" + login + ")", (build.ROOT / name).read_text(encoding="utf-8"))
        for wb in (False, True):
            files = build.payload(wb)
            for page in ("SKILL.md", "references/browser.md", "references/system.md"):
                self.assertIn("](" + login + ")", files[page])
            for guide in ("browser", "session"):
                ref = "references/" + guide + ".md"
                self.assertIn(ref, files)
                self.assertIn("@" + ref if wb else "](" + ref + ")", files["SKILL.md"])
            profile = "templates/profile.json" if wb else "assets/profile.json"
            self.assertEqual(json.loads(files[profile])["rules"], [])

    def test_private_windows_path_blocked(self):
        with tempfile.TemporaryDirectory() as d, patch.object(build, "SKILL", Path(d)), \
                patch.object(build, "FILES", ["SKILL.md"]):
            test_file = Path(d) / "SKILL.md"
            for sep in ("/", "\\"):
                test_file.write_text("X:" + sep + "data" + sep + "receipt.pdf", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "人工检查"):
                    build.payload()
            test_file.write_text("https://example.org/", encoding="utf-8")
            self.assertIn("SKILL.md", build.payload())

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
                inventory = dest / "inventory.json"
                inventory.write_text('{"F1":"missing.pdf"}', encoding="utf-8")
                checked = subprocess.run([sys.executable, "-B", "scripts/check_files.py", str(inventory)],
                                         cwd=cwd, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                self.assertEqual(checked.returncode, 2)
                self.assertIn("F1", json.loads(checked.stdout)["待核"])
                ledger = json.loads((cwd / example).read_text(encoding="utf-8"))
                guide = (cwd / "references/ledger.md").read_text(encoding="utf-8")
                row = json.loads(re.search(r"```json\n(.*?)\n```", guide, re.S)[1])
                ledger["rows"][0] = row
                test_file = dest / "example.json"
                test_file.write_text(json.dumps(ledger), encoding="utf-8")
                ok = subprocess.check_output([sys.executable, "-B", "scripts/audit.py", str(test_file)],
                                             cwd=cwd, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                self.assertEqual(json.loads(ok), json.loads(tested))
                row["readback"]["observed"]["pages"].remove("TRIP-P1")
                test_file.write_text(json.dumps(ledger), encoding="utf-8")
                failed = subprocess.run([sys.executable, "-B", "scripts/audit.py", str(test_file)],
                                        cwd=cwd, capture_output=True, env=dict(os.environ, PYTHONIOENCODING="utf-8"))
                self.assertEqual(failed.returncode, 2)
                self.assertIn("TRIP-P1", failed.stderr.decode("utf-8"))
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
