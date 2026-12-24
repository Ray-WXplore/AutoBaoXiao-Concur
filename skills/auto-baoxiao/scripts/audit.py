"""Offline ledger checks. Python 3.9+. No network, no file writes."""
import argparse
import json
import sys
import unicodedata
from pathlib import Path

STATES = {"ready": "材料齐待录", "verified": "草稿已回读", "pending": "待核", "excluded": "排除"}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def obj(data, required, optional="", where="台账"):
    check(type(data) is dict, where + " 应为对象")
    keys = set(required.split())
    check(keys <= data.keys(), where + " 缺字段 " + str(sorted(keys - data.keys())))
    extra = data.keys() - keys - set(optional.split())
    check(not extra, where + " 未知字段 " + str(sorted(extra)))
    return data


def unique(pairs):
    data = dict(pairs)
    check(len(data) == len(pairs), "JSON 存在重复键")
    return data


def string(s, label):
    check(type(s) is str and s.strip() and s.isprintable() and s == s.strip(), label + " 需有效文本")
    return s


def key(s):
    return "".join(unicodedata.normalize("NFKC", string(s, "标识")).casefold().split())


def cents(n, label, signed=False):
    check(type(n) is int and (signed or n >= 0), label + " 必须用整数分")
    return n


def split(total, weights):
    """Largest remainder, stable by input position. Only when policy allows."""
    cents(total, "总额")
    check(weights and all(type(w) is int and w > 0 for w in weights), "权重须是正整数")
    denominator = sum(weights)
    parts = [divmod(total * w, denominator) for w in weights]
    result = [q for q, _ in parts]
    for i in sorted(range(len(result)), key=lambda i: -parts[i][1])[:total-sum(result)]:
        result[i] += 1
    return result


def page_ids(pages, label):
    check(type(pages) is list and pages, label + " 需逐页列出附件代号")
    check(len({key(p) for p in pages}) == len(pages), label + " 附件页重复")
    return set(pages)


def verify_details(row, label):
    """Compare independent snapshots. Old ledgers without snapshots remain valid."""
    read = row.get("readback", {})
    if "expected" not in row:
        check("observed" not in read, label + " 缺保存前的附件与字段清单")
        return
    plan = obj(row["expected"], "pages", "city invoice_status", label + " expected")
    pages = page_ids(plan["pages"], label)
    for field in ("city", "invoice_status"):
        if field in plan:
            string(plan[field], label + " " + field)
    if row["state"] == "ready":
        return
    required = set(plan)
    if row["personal"]:
        required.add("personal")
    if "items" in row:
        required.add("remaining")
    actual = obj(read.get("observed"), " ".join(sorted(required)), "personal remaining",
                 label + " 回读 observed")
    seen = page_ids(actual["pages"], label + " 回读")
    check(pages == seen, f"{label} 附件页不符，缺 {sorted(pages-seen)}，多 {sorted(seen-pages)}")
    for field, title in (("city", "购买城市"), ("invoice_status", "发票状态")):
        if field in plan:
            check(actual[field] == plan[field], label + " " + title + "回读不符")
    if "personal" in actual:
        check(cents(actual["personal"], label) == row["personal"], label + " 自费回读不符")
    if "remaining" in actual:
        check(cents(actual["remaining"], label) == 0, label + " 明细剩余未归零")


def audit(data):
    obj(data, "version currency baseline documents rows", "prior_sources")
    check(type(data["version"]) is int and data["version"] == 1, "仅支持版本 1")
    check(data["currency"] == "CNY", "本版仅核人民币，其他币种另核")
    for field in ("documents", "rows", "prior_sources"):
        check(type(data.get(field, [])) is list, field + " 应为数组")
    base = obj(data["baseline"], "count net", where="baseline")
    check(data["rows"] and cents(base["count"], "行数") == len(data["rows"]), "空台账或与基线行数不一致")
    prev = {key(s) for s in data.get("prior_sources", [])}
    docs, balances, ids, sources, saved = {}, {}, set(), set(), set()
    for d in data["documents"]:
        obj(d, "id total used", where="document")
        k = key(d["id"])
        check(k not in docs, "重复票据 " + d["id"])
        available = cents(d["total"], "票面") - cents(d["used"], "以前占用")
        check(available >= 0 and d["total"] > 0, "票面或已用额错误 " + k)
        docs[k], balances[k] = d["id"], available
    totals = {v: {"笔数": 0, "流水分": 0, "申请分": 0} for v in STATES.values()}
    review, net, personal = [], 0, 0
    by_payer = {"card": 0, "employee": 0, "direct": 0}
    for row in data["rows"]:
        obj(row, "id source payer net state claim personal alloc",
            "note evidence readback items expected", "row")
        label = string(row["id"], "行号")
        k, s = key(label), key(row["source"])
        check(k not in ids and s not in sources, label + " 重复行或重复交易")
        ids.add(k)
        sources.add(s)
        state = string(row["state"], label)
        check(state in STATES, label + " 不支持的状态")
        check(row["payer"] in ("card", "employee", "direct", "unknown"), label + " 付款类型错误")
        amount = cents(row["net"], label, signed=True)
        claim = cents(row["claim"], label)
        own = cents(row["personal"], label)
        net += amount
        check(type(row["alloc"]) is dict, label + " alloc 应为对象")
        active = state in ("ready", "verified")
        if not active:
            check(not (claim or own or row["alloc"] or "readback" in row or "items" in row
                       or "expected" in row), label + " 待核或排除项不得计入")
            review.append([label, STATES[state], amount, string(row.get("note"), label + " 待办原因")])
        else:
            check(s not in prev, label + " 来源已在其他报告使用")
            check(amount > 0 and claim > 0 and amount == claim + own, label + " 实付与申请、自费不平")
            check(row["payer"] != "unknown", label + " 付款归属待确认")
            string(row.get("evidence"), label + " 凭证依据")
            if own:
                string(row.get("note"), label + " 自费依据")
            if "items" in row:
                items = row["items"]
                check(type(items) is list and items and
                      sum(cents(x, label) for x in items) == amount, label + " 明细合计不平")
            used = 0
            for doc, n in row["alloc"].items():
                ref = key(doc)
                check(ref in docs and docs[ref] == doc, label + " 票据标识不匹配 " + ref)
                check(cents(n, label) > 0, label + " 分配额须大于零")
                balances[ref] -= n
                check(balances[ref] >= 0, label + " 票额超用 " + doc)
                used += n
            check(used == claim, label + " 凭证分配与申请不平")
            if state == "verified":
                read = obj(row.get("readback"), "line claim docs fields attachments", "observed", label)
                actual = key(read["line"])
                check(actual not in saved, label + " 已回读行重复")
                saved.add(actual)
                check(cents(read["claim"], label) == claim and read["fields"] is True
                      and read["attachments"] is True and type(read["docs"]) is list
                      and all(type(x) is str for x in read["docs"])
                      and sorted(read["docs"]) == sorted(row["alloc"]), label + " 保存回读未通过")
            else:
                check("readback" not in row, label + " 回读不明先列待核")
            verify_details(row, label)
            personal += own
            by_payer[row["payer"]] += claim
        totals[STATES[state]]["笔数"] += 1
        totals[STATES[state]]["流水分"] += amount
        totals[STATES[state]]["申请分"] += claim
    check(cents(base["net"], "基线净额", signed=True) == net, "与基线流水合计不一致")
    return {"币种": "CNY", "流水合计分": net, "分类": totals,
            "已核材料对应申请分": sum(t["申请分"] for t in totals.values()),
            "其中个人垫付拟收分": by_payer["employee"],
            "其中公司卡分": by_payer["card"], "其中公司直付分": by_payer["direct"],
            "部分自费分": personal,
            "待核及排除明细": review,
            "票面未分配分": {docs[k]: n for k, n in balances.items() if n},
            "范围": "只核输入数据。未访问系统、未验真、未核完整历史、未提交。"}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("path", type=Path, nargs="?")
    p.add_argument("--split", nargs="+", type=int, help="总分 权重1 权重2 ...")
    args = p.parse_args()
    try:
        if args.split is not None:
            check(args.path is None, "拆分和台账须分别执行")
            result = split(args.split[0], args.split[1:])
        else:
            check(args.path is not None, "请指定台账路径")
            result = audit(json.loads(args.path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, RecursionError) as exc:
        print("中止汇总，" + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
