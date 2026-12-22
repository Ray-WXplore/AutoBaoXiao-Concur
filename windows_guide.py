"""Offline companion to references/windows.md. Only render this guide's Markdown subset."""
import re
from html import escape

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f4f4ee;color:#193832;font:16px/1.75 system-ui,"Microsoft YaHei",sans-serif;overflow-wrap:anywhere}
main{max-width:950px;margin:auto;padding:24px clamp(14px,4vw,40px)}
header,footer{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;color:#42645d;font-size:.88rem}
header{padding-bottom:14px;border-bottom:1px solid #c8d7cf}
header b{color:#123d35;font-size:1.2rem}
h1,h2,h3{line-height:1.35}
h1{font-size:clamp(1.75rem,4.5vw,2.6rem);margin:30px 0 12px;letter-spacing:-.02em}
h2{font-size:1.35rem;margin:0 0 14px}
h3{font-size:1.1rem;margin:21px 0 9px}
p,ol,ul{margin:10px 0}
ol,ul{padding-left:1.6rem}
li{padding-left:.2rem;margin:8px 0}
li::marker{color:#126858;font-weight:700}
a{color:#006352;text-underline-offset:3px}
a:hover{color:#843a10}
a:focus-visible{outline:3px solid #bf5600;outline-offset:4px}
nav{margin:24px 0 12px}
.devices{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.devices a{display:block;border:1px solid #b0cfc0;border-radius:13px;padding:14px 18px;text-decoration:none;background:#e0efe5}
.devices a:hover{border-color:#086352;background:#f6fff8;color:#075549}
.devices strong{font-size:1.2rem;display:block}
.devices span{float:right}
.shortcuts{display:flex;flex-wrap:wrap;gap:0 22px;margin-top:8px;font-size:.92rem}
.shortcuts a{padding:8px 0}
.next{display:flex;flex-wrap:wrap;gap:7px 16px;padding-top:12px;border-top:1px solid #d2ded7;font-size:.92rem}
.wide{overflow-x:auto}
table{font-size:.93rem;border-collapse:collapse;width:100%;min-width:580px}
th,td{border:1px solid #bfcec7;text-align:left;vertical-align:top;padding:8px}
th{background:#e0efe5}td:first-child{width:8em;font-weight:650}
@media(max-width:740px){
 .devices{grid-template-columns:1fr;gap:8px}.devices a{padding:10px 16px}
 .devices strong{font-size:1.08rem}.shortcuts{display:grid;grid-template-columns:1fr 1fr;gap:0 12px}
}
nav small{color:#395d53;font-size:.9rem}
section{margin:16px 0;padding:clamp(16px,3.2vw,32px);background:#fff;border:1px solid #d2ded7;border-radius:14px;scroll-margin-top:12px}
section:target{border-color:#0a6653;box-shadow:inset 4px 0 #0a6653}
section>:last-child{margin-bottom:0}
code,pre{font:95%/1.7 ui-monospace,Consolas,monospace;background:#eef3f0;border-radius:5px}
code{padding:.12em .32em}
pre{padding:14px;white-space:pre-wrap;user-select:all}
pre code{padding:0}
footer{margin:24px 0}
@media print{
 body{font-size:11pt;background:white;color:black}main,section{padding:0}
 nav,footer,.next{display:none}.wide{overflow:visible}table{min-width:0}section,section:target{border:0;box-shadow:none}
 h2,h3{break-after:avoid}li,pre{break-inside:avoid}
 a[href^="https"]::after{content:" (" attr(href) ")";font-size:9pt}
}
"""

INLINE = re.compile(r'`([^`]+)`|\[([^\]]+)\]\((https://[^\s)]+)\)|\*\*([^*]+)\*\*')


def _inline(text):
    def markup(m):
        code, label, url, strong = m.groups()
        if code:
            return f"<code>{code}</code>"
        if url:
            return f'<a href="{url}" rel="noreferrer">{label}</a>'
        return f"<strong>{strong}</strong>"
    return INLINE.sub(markup, escape(text))


DEVICES = [
    ("A", "安卓", "微软「手机连接」"),
    ("B", "iPhone", "华硕 GlideX（安卓也可试）"),
    ("H", "鸿蒙", "华为多屏协同或传文件"),
]
SHORTCUTS = [
    ("start", "开始前检查"),
    ("C", "C · 安卓进阶"),
    ("D", "D · 测试 AI 操作"),
    ("E", "E · 不连手机继续"),
]


def _navigation():
    cards = [
        f'<a href="#{key}"><strong>{key} · {label} <span aria-hidden="true">↘</span></strong>'
        f'<small>{caption}</small></a>' for key, label, caption in DEVICES
    ]
    links = [f'<a href="#{key}">{label}</a>' for key, label in SHORTCUTS]
    return ('<nav aria-label="选择手机或步骤"><div class="devices">' + "".join(cards) +
            '</div><div class="shortcuts">' + "".join(links) + '</div></nav>')


def _block(lines):
    """Consecutive list or table rows, or a single paragraph block."""
    for pattern, tag in ((r"^\d+\. ", "ol"), (r"^- ", "ul")):
        if all(re.match(pattern, line) for line in lines):
            items = "".join("<li>" + _inline(re.sub(pattern, "", line)) + "</li>" for line in lines)
            return f"<{tag}>{items}</{tag}>"
    if all(line.startswith("|") for line in lines):
        rows = []
        for i, line in enumerate(lines):
            if i == 1:
                continue
            tag = "td" if i else "th"
            cells = [f"<{tag}>{_inline(s.strip())}</{tag}>" for s in line.strip("|").split("|")]
            rows.append("<tr>" + "".join(cells) + "</tr>")
        return ('<div class="wide" tabindex="0" role="region" aria-label="手机操作测试表">'
                f'<table><thead>{rows[0]}</thead><tbody>{"".join(rows[1:])}</tbody></table></div>')
    return "<p>" + _inline(" ".join(lines)) + "</p>"


def render(markdown: str) -> str:
    """Build a script-free HTML page with local navigation instead of Mermaid."""
    first, *lines = markdown.strip().splitlines()
    if not first.startswith("# "):
        raise ValueError("缺 Windows 指南标题")
    title = escape(first[2:])
    output = [f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>{title} · AutoBaoXiao</title><style>{STYLE}</style></head>
<body><main id="top"><header><b>AutoBaoXiao</b><span>离线指南 · 点击厂商链接才会联网</span></header>
<h1>{title}</h1>"""]
    sections = []
    source = iter(lines)
    for line in source:
        if not line.strip():
            continue
        if line.startswith("```"):
            code = []
            for content in source:
                if content.strip() == "```":
                    break
                code.append(content)
            else:
                raise ValueError("未闭合的代码块")
            if line == "```mermaid":
                output.append(_navigation())
            else:
                output.append("<pre><code>" + escape("\n".join(code)) + "</code></pre>")
        elif line.startswith("## "):
            if sections:
                output.append('<div class="next">')
                if sections[-1] in ("A", "B", "H", "C"):
                    output.append('<a href="#D">已连接，测试 AI</a><a href="#E">用现有文件继续</a>')
                output.append('<a href="#top">回到顶部 ↑</a></div></section>')
            heading = line[3:].strip()
            key = "start" if heading == "开始前" else heading.split()[0]
            sections.append(key)
            output.append(f'<section id="{escape(key)}"><h2>{_inline(heading)}</h2>')
        else:
            block = [line]
            for content in source:
                if not content.strip():
                    break
                block.append(content)
            output.append(_block(block))
    if sections != ["start", "A", "B", "H", "C", "D", "E"]:
        raise ValueError("请同步 Windows 指南标题和离线导航")
    output.append('</section><footer><span>AutoBaoXiao · Windows</span>'
                  '<a href="#top">回到顶部 ↑</a></footer></main></body></html>')
    return "\n".join(output)
