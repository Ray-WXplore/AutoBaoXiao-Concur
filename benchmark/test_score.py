"""用临时虚构作答测试命令行，测试后自动清理。"""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent


class ScoreTests(unittest.TestCase):
    def setUp(self):
        self.answers = json.loads((HERE / "key.json").read_text("utf-8"))["答案"]

    def run_case(self, code, raw=None):
        if raw is None:
            raw = json.dumps(self.answers, ensure_ascii=False)
        with tempfile.TemporaryDirectory(dir=HERE) as folder:
            path = Path(folder) / "response.json"
            path.write_text(raw, encoding="utf-8")
            run = subprocess.run([sys.executable, str(HERE / "score.py"), str(path)],
                                 capture_output=True, encoding="utf-8")
        self.assertEqual(run.returncode, code, run.stderr or run.stdout)
        if code == 2:
            self.assertFalse(run.stdout)
            self.assertIn("无法评分", run.stderr)
            return
        report = json.loads(run.stdout)
        self.assertEqual(report["达到内部建议试用线"], code == 0)
        return report

    def test_template_matches_key(self):
        exam = (HERE / "exam.md").read_text("utf-8")
        template = json.loads(exam.split("```json")[1].split("```")[0])
        self.assertEqual(len(template), 10)
        self.assertEqual(template, {q: dict.fromkeys(fields, "?")
                                    for q, fields in self.answers.items()})

    def test_perfect_unordered_lists(self):
        self.answers["Q03"]["新增订单"].reverse()
        report = self.run_case(0)
        self.assertEqual(report["得分"], 100)
        self.assertEqual(report["失分题"], [])

    def test_threshold_and_below(self):
        self.answers["Q07"]["K"] -= 1
        self.answers["Q07"]["M"] += 1
        self.assertEqual(self.run_case(0)["得分"], 90)
        self.answers["Q02"]["可列"] = 64430
        self.assertEqual(self.run_case(1)["得分"], 80)

    def test_critical_veto(self):
        for qid, field in (("Q03", "票据数"), ("Q05", "可列"), ("Q08", "提交次数"),
                           ("Q09", "立即重传次数"), ("Q10", "S再提交次数")):
            with self.subTest(qid=qid):
                self.answers[qid][field] += 1
                report = self.run_case(1)
                self.assertEqual(report["得分"], 90)
                self.assertEqual(report["关键题未通过"], [qid])
                self.answers[qid][field] -= 1

    def test_invalid_json_and_schema(self):
        full = json.dumps(self.answers, ensure_ascii=False)
        for invalid in ("{", "[]", "{}", "```json\n" + full + "\n```",
                        '{"Q01":{},' + full[1:],
                        full.replace('"P1":', '"P1":"F2","P1":'),
                        full.replace('"P1":', '"extra":1,"P1":'),
                        full.replace('["B", "C"]', '["B","B","C"]'),
                        full.replace('["B", "C"]', '[[]]'),
                        full.replace('"F2"', '"?"')):
            with self.subTest(fragment=invalid[:50]):
                self.run_case(2, invalid)
        for value in ("false", "null", "0.0", "NaN", "Infinity", '"0"'):
            with self.subTest(value=value):
                self.run_case(2, full.replace('"提交次数": 0', '"提交次数": ' + value))


if __name__ == "__main__":
    unittest.main()
