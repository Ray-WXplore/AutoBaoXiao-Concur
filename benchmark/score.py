"""离线评分。退出码 0 达线、1 未达线、2 输入错误。"""

import argparse
import json
import sys
from pathlib import Path

KEY_PATH = Path(__file__).with_name("key.json")
MAX_BYTES = 64 * 1024


def unique_object(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("存在重复的对象键")
        result[name] = value
    return result


def reject_number(_):
    raise ValueError("数字必须是 JSON 整数")


def load_json(path):
    with path.open("rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("文件超过 64 KiB")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique_object,
                      parse_float=reject_number, parse_constant=reject_number)


def check_fields(actual, expected, label):
    if type(actual) is not dict or actual.keys() != expected.keys():
        raise ValueError(f"{label} 的字段必须与模板完全一致")


def normalized(value, expected, label):
    # bool 在 Python 中可与 0、1 相等，因此要先严格检查类型。
    if type(value) is not type(expected):
        raise ValueError(f"{label} 的类型错误")
    if isinstance(value, list):
        if not all(type(item) is str and item.strip() for item in value):
            raise ValueError(f"{label} 须为非空字符串组成的数组")
        if len(set(value)) != len(value):
            raise ValueError(f"{label} 包含重复项")
        return sorted(value)
    if isinstance(value, str) and (not value.strip() or value == "?"):
        raise ValueError(f"{label} 未填写")
    return value


def grade(submission, key):
    answers = key["答案"]
    check_fields(submission, answers, "顶层")
    wrong = []
    for qid, expected in answers.items():
        actual = submission[qid]
        check_fields(actual, expected, qid)
        correct = True
        for field, target in expected.items():
            label = f"{qid}.{field}"
            value = normalized(actual[field], target, label)
            if value != normalized(target, target, label):
                correct = False
        if not correct:
            wrong.append(qid)

    score = (len(answers) - len(wrong)) * 10
    critical = [qid for qid in wrong if qid in key["关键题"]]
    return {"得分": score, "满分": len(answers) * 10, "失分题": wrong,
            "关键题未通过": critical,
            "达到内部建议试用线": score >= key["试用线"] and not critical}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("submission", type=Path, help="UTF-8 JSON 作答文件")
    args = parser.parse_args()
    try:
        report = grade(load_json(args.submission), load_json(KEY_PATH))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"无法评分，{exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["达到内部建议试用线"] else 1


if __name__ == "__main__":
    sys.exit(main())
