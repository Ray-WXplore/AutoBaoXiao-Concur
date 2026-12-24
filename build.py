"""Build two deterministic offline skill ZIPs from an explicit public manifest."""
import argparse
import json
import re
import zipfile
from pathlib import Path

from windows_guide import render

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / "skills/auto-baoxiao"
VERSION = "0.2.3"
WINDOWS_GUIDE = "Windows手机连接指南.html"
NOTICE = "assets/disclaimer.txt"
NOTICE_NAME = "00-免责声明.txt"
GUIDES = "browser evidence learn ledger meals mobile preflight rides session stay system tickets windows".split()
FILES = ["SKILL.md", NOTICE, "scripts/audit.py", "scripts/check_files.py", "scripts/preflight.py", "agents/openai.yaml",
         "assets/demo.json", "assets/blank.json", "assets/profile.json", "assets/resume.md"]
FILES += ["references/" + i + ".md" for i in GUIDES]
WB = f"""display_name: AutoBaoXiao 报销助手
display_name_en: AutoBaoXiao Expense Assistant
description_zh: 学习报销规则，核对发票和流水，整理差旅草稿及缺件清单。
description_en: Match business receipts, reconcile expenses and review draft reports.
version: "{VERSION}"
author: AutoBaoXiao
"""


def payload(workbuddy=False):
    files = {}
    for rel in FILES:
        path = SKILL / rel
        if path.is_symlink() or not path.resolve().is_relative_to(SKILL.resolve()):
            raise ValueError("拒绝链接 " + rel)
        if workbuddy and rel.startswith("agents/"):
            continue
        value = path.read_text(encoding="utf-8")
        if re.search(r'(/Users/|(?<![A-Za-z])[A-Za-z]:[\\/]|@[\w.-]+\.[a-zA-Z]{2,}|(?<!\d)\d{11,}(?!\d)|BEGIN PRIVATE KEY|TODO:)', value):
            raise ValueError("需人工检查的标记 " + rel)
        if rel.endswith(".json"):
            data = json.loads(value)
            if rel == "assets/profile.json":
                # Fail closed even when a populated profile contains no email or account numbers.
                blank = {"schema": "auto-baoxiao/profile/1", "rules": [], "reviewed": None,
                         "scope": dict.fromkeys(("entity", "unit", "region", "effective"), "")}
                if data != blank:
                    raise ValueError("公开包只能包含空白规则模板")
        if workbuddy:
            if rel == "SKILL.md":
                head, body = value[4:].split("\n---\n", 1)
                value = "---\n" + head + "\n" + WB + "---\n" + body
                value = re.sub(r'\[([^\]]+)\]\((references/[^)]+)\)', r'\1 @\2 ', value)
            rel = rel.replace("assets/", "templates/")
            value = value.replace("assets/", "templates/")
        files[rel] = value
    for name, text in files.items():
        if not name.endswith(".md"):
            continue
        refs = re.findall(r'\]\(([^)]+)\)', text) + re.findall(r'@(references/\S+\.md)', text)
        for ref in refs:
            if ref.startswith("https://"):
                continue
            resolved = (ROOT / name).parent.joinpath(ref).resolve().relative_to(ROOT).as_posix()
            if resolved not in files:
                raise ValueError("缺引用 " + ref)
    return files


def build(destination, wb):
    files = payload(wb)
    target = destination / ("auto-baoxiao-" + ("workbuddy" if wb else "standard") + "-" + VERSION + ".zip")
    destination.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        raise ValueError("输出不能是链接")
    with zipfile.ZipFile(target, "w") as archive:
        for name, text in sorted(files.items()):
            entry = zipfile.ZipInfo("auto-baoxiao/" + name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, text.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(target) as archive:
        if archive.testzip() is not None or len(archive.namelist()) != len(files):
            raise ValueError("压缩包校验失败")
    return target


def assessment(destination):
    folder = ROOT / "benchmark"
    html = (folder / "page.html").read_text(encoding="utf-8")
    exam = (folder / "exam.md").read_text(encoding="utf-8")
    key = json.loads((folder / "key.json").read_text(encoding="utf-8"))
    for token, data in [("__ABX_EXAM__", exam), ("__ABX_KEY__", key)]:
        html = html.replace(token, json.dumps(data, ensure_ascii=False).replace("<", r"\u003c"))
    destination.mkdir(parents=True, exist_ok=True)
    out = destination / "AutoBaoXiao-quiz-1.html"
    if out.is_symlink():
        raise ValueError("输出不能是链接")
    out.write_text(html, encoding="utf-8")
    return out


def kit(destination):
    notice = SKILL / NOTICE
    artifacts = [build(destination, mode) for mode in (False, True)]
    artifacts.append(assessment(destination))
    output = destination / ("AutoBaoXiao-trial-" + VERSION + ".zip")
    if output.is_symlink():
        raise ValueError("输出不能是链接")
    intro = ROOT / "docs" / "start.md"
    if intro.is_symlink() or not intro.resolve().is_relative_to(ROOT):
        raise ValueError("不接受说明文件链接")
    guide = render(payload()["references/windows.md"]).encode("utf-8")
    with zipfile.ZipFile(output, "w") as archive:
        entries = {NOTICE_NAME: notice.read_bytes(), "先读我.md": intro.read_bytes(), WINDOWS_GUIDE: guide}
        entries.update({path.name: path.read_bytes() for path in artifacts})
        for name, data in entries.items():
            f = zipfile.ZipInfo("AutoBaoXiao/" + name)
            f.create_system = 3
            f.external_attr = 0o100644 << 16
            archive.writestr(f, data, compress_type=zipfile.ZIP_DEFLATED)
    return artifacts + [output]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "dist")
    for result in kit(parser.parse_args().out):
        print(result)
