import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "auto-baoxiao"
sys.path.insert(0, str(SKILL / "scripts"))
from audit import audit, split, unique


class AuditTest(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((SKILL / "assets/demo.json").read_text(encoding="utf8"))
        self.rows = self.data["rows"]

    def rejected(self, part):
        with self.assertRaisesRegex(ValueError, part):
            audit(self.data)

    def test_totals(self):
        report = audit(self.data)
        self.assertEqual(report["流水合计分"], 75625)
        self.assertEqual(report["已核材料对应申请分"], 70125)
        self.assertEqual(report["其中个人垫付拟收分"], 9300)
        self.assertEqual(report["其中公司卡分"], 60825)
        self.assertEqual(report["其中公司直付分"], 0)
        self.assertEqual(report["部分自费分"], 2600)
        self.assertEqual(report["分类"]["草稿已回读"]["申请分"], 6000)
        self.assertEqual(report["分类"]["待核"]["笔数"], 1)
        self.assertEqual(report["分类"]["排除"]["流水分"], -1200)
        self.assertEqual(report["票面未分配分"], {"V-INN": 2600})

    def test_split(self):
        self.assertEqual(split(10001, [2, 3, 2]), [2858, 4286, 2857])
        for n in range(500):
            self.assertEqual(sum(split(n, [1] * 7)), n)
        for weights in ([], [0, 1], [True], [-1, 2]):
            with self.assertRaises(ValueError):
                split(100, weights)

    def test_prior(self):
        self.rows[0]["source"] = "past-RIDE"
        self.rejected("来源已")

    def test_duplicate_sources(self):
        self.rows[2]["source"] = "RIDE-1"
        self.rejected("重复交易")

    def test_same_document(self):
        self.data["documents"].append({"id": "Ｖ-ride", "total": 10, "used": 0})
        self.rejected("重复票据")

    def test_double_use(self):
        self.data["documents"][0]["used"] += 1
        self.rejected("票额超用")

    def test_bad_claim(self):
        self.rows[3]["personal"] += 1
        self.rejected("自费不平")

    def test_bad_itemization(self):
        self.rows[3]["items"][0] -= 1
        self.rejected("明细合计")

    def test_bad_alloc(self):
        self.rows[2]["alloc"].pop("V-DELIVERY")
        self.rejected("凭证分配")

    def test_mismatch(self):
        for field, bad in (("claim", 999), ("docs", ["V-INN"]), ("fields", 1), ("attachments", False)):
            with self.subTest(field=field):
                data = deepcopy(self.data)
                data["rows"][0]["readback"][field] = bad
                with self.assertRaisesRegex(ValueError, "回读未通过"):
                    audit(data)

    def test_repeated_online_row(self):
        self.rows[1].update(state="verified", readback=dict(self.rows[0]["readback"], claim=7325))
        self.rejected("已回读行重复")

    def test_optional_page_check(self):
        before = audit(self.data)
        row = self.rows[0]
        row["expected"] = {"pages": ["V-RIDE-P1", "TRIP-P1"], "city": "示例市", "invoice_status": "发票"}
        self.rejected("observed")
        seen = row["readback"]["observed"] = deepcopy(row["expected"])
        seen["pages"].reverse()
        self.assertEqual(audit(self.data), before)
        for field, value, reason in [
            ("pages", ["V-RIDE-P1"], "缺 .*TRIP-P1"),
            ("pages", ["V-RIDE-P1", "OTHER-P1"], "附件页不符"),
            ("pages", ["V-RIDE-P1", "TRIP-P1", "OTHER-P1"], "多 .*OTHER-P1"),
            ("pages", ["V-RIDE-P1", "Ｖ-ride-P1"], "附件页重复"),
            ("pages", "TRIP-P1", "逐页"),
            ("pages", [], "逐页"),
            ("city", "同名区", "购买城市"),
            ("invoice_status", "没有发票", "发票状态"),
            ("remaining", False, "整数分"),
            ("personal", 1, "自费回读"),
        ]:
            with self.subTest(field=field, value=value):
                saved = dict(seen)
                seen[field] = value
                self.rejected(reason)
                seen.clear()
                seen.update(saved)
        del seen["city"]
        self.rejected("缺字段.*city")
        del row["expected"]
        self.rejected("缺保存前")

    def test_itemized_readback(self):
        row = self.rows[3]
        row["expected"] = {"pages": ["INN-1", "FOLIO-1", "FOLIO-2"]}
        self.assertEqual(audit(self.data)["部分自费分"], 2600)
        observed = deepcopy(row["expected"])
        row.update(state="verified", readback=dict(line="SIM/4", claim=47500, docs=["V-INN"],
                                                   fields=True, attachments=True, observed=observed))
        self.rejected("缺字段.*personal")
        observed.update(personal=2600)
        self.rejected("缺字段.*remaining")
        observed.update(remaining=1)
        self.rejected("剩余未归零")
        observed.update(remaining=0, personal=0)
        self.rejected("自费回读")
        observed.update(personal=2600)
        self.assertEqual(audit(self.data)["分类"]["草稿已回读"]["申请分"], 53500)

    def test_invalid_plan(self):
        for plan in (None, {}, {"pages": ["A", "a"]}, {"pages": ["A"], "city": " "},
                     {"pages": ["A"], "unexpected": 1}):
            self.rows[1]["expected"] = plan
            with self.subTest(plan=plan), self.assertRaises(ValueError):
                audit(self.data)
        del self.rows[1]["expected"]
        self.rows[4]["expected"] = {"pages": ["A"]}
        self.rejected("待核或排除")

    def test_no_inference(self):
        self.rows[1]["payer"] = "unknown"
        self.rejected("待确认")

    def test_pending(self):
        self.rows[4]["claim"] = 4100
        self.rejected("待核或排除")

    def test_totals_changed(self):
        self.data["baseline"]["net"] -= 1
        self.rejected("基线流水")

    def test_currency(self):
        self.data["currency"] = "USD"
        self.rejected("仅核人民币")

    def test_type(self):
        for invalid in (True, 6000.0, "6000", -1):
            self.rows[0]["claim"] = invalid
            self.rejected("整数分")

    def test_blank(self):
        with self.assertRaises(ValueError):
            audit(json.loads((SKILL / "assets/blank.json").read_text()))

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            json.loads('{"V":1,"V":2}', object_pairs_hook=unique)


if __name__ == "__main__":
    unittest.main()
