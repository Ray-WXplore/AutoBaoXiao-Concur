import io
import json
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills" / "auto-baoxiao" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from check_files import inventory, problem


def zipped(name, data=b"test-body"):
    blob = io.BytesIO()
    with zipfile.ZipFile(blob, "w") as z:
        z.writestr(name, data)
    return blob.getvalue()


class InventoryTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = self.root / "files.json"

    def run_plan(self, files):
        self.plan.write_text(json.dumps(files), encoding="utf-8-sig")
        return inventory(self.plan)

    def test_missing_duplicate_and_unlisted(self):
        pdf = b"%PDF-1.7\nsample\n%%EOF"
        files = {"发票.pdf": pdf, "copy.PDF": pdf, "empty.png": b"", "bad.pdf": b"<html>",
                 "notice.zip": zipped("bill.xml"), "unrelated.pdf": pdf}
        for name, data in files.items():
            (self.root / name).write_bytes(data)
        with patch.object(Path, "iterdir", side_effect=AssertionError("do not scan folders")):
            result = self.run_plan({"F1": "发票.pdf", "F2": "copy.PDF", "F3": "empty.png",
                                    "F4": "bad.pdf", "F5": "notice.zip", "F6": "missing.ofd"})
        self.assertEqual(result["清单项数"], 6)
        self.assertEqual(result["初检无异常"], ["F1", "F5"])
        self.assertEqual(set(result["待核"]), {"F2", "F3", "F4", "F6"})
        self.assertIn("F1", result["待核"]["F2"])
        self.assertNotIn("发票.pdf", str(result))
        for name, data in files.items():
            self.assertEqual((self.root / name).read_bytes(), data)

    def test_manifest_scope(self):
        for name in ("../file.pdf", "/file.pdf", r"dir\file.pdf", "secret.txt", "x:y.pdf",
                     "CON.pdf", "source.exe", 23, "file.pdf\n"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.run_plan({"F1": name})
        for obj in ([], {}, {"real-name": "a.pdf"}):
            with self.assertRaises(ValueError):
                self.run_plan(obj)
        self.plan.write_text('{"F1":"a.pdf","F1":"b.pdf"}', encoding="utf-8")
        with self.assertRaises(ValueError):
            inventory(self.plan)

    def test_symlink_not_read(self):
        (self.root / "a.xml").write_bytes(b"test")
        try:
            (self.root / "link.xml").symlink_to(self.root / "a.xml")
        except OSError:
            self.skipTest("local symlink unavailable")
        self.assertIn("F1", self.run_plan({"F1": "link.xml"})["待核"])

    def test_bad_archives(self):
        good = zipped("receipt.xml")
        self.assertIsNone(problem(good, ".zip"))
        self.assertIsNone(problem(good, ".ofd"))
        for body in (good.replace(b"test-body", b"TEST-body"), b"broken", zipped("empty", b""),
                     zipped("../foo"), zipped(r"..\foo"), zipped("/absolute")):
            self.assertIsNotNone(problem(body, ".zip"))
        with patch("check_files.LIMIT", 8):
            self.assertIsNotNone(problem(good, ".zip"))


if __name__ == "__main__":
    unittest.main()
