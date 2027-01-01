#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把全书导出成一份 PDF（离线 HTML → 浏览器打印）

    python scripts/build_pdf.py                 # 生成 dist/how-to-develop-better.pdf
    python scripts/build_pdf.py --keep-html     # 保留中间 HTML

不依赖任何第三方库：自带的极简 Markdown → HTML 转换 + 调用本机 Edge/Chrome 无头打印。
"""
from __future__ import annotations

import argparse
import io
import os
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
DIST = os.path.join(ROOT, "dist")

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]

CSS = """
@page { size: A4; margin: 18mm 16mm; }
body { font-family: "Microsoft YaHei", "PingFang SC", sans-serif; font-size: 10.5pt; line-height: 1.65; color: #1c1f26; }
h1 { font-size: 20pt; margin: 26px 0 10px; padding-bottom: 6px; border-bottom: 2px solid #2b6cb0; }
h2 { font-size: 14pt; margin: 20px 0 8px; color: #2b6cb0; }
h3 { font-size: 12pt; margin: 14px 0 6px; }
h4 { font-size: 11pt; margin: 12px 0 5px; color: #33415c; }
h4 { break-after: avoid-page; }
p { margin: 6px 0; }
ul, ol { margin: 6px 0 8px 20px; padding: 0; }
li { margin: 3px 0; }
blockquote { margin: 8px 0; padding: 6px 12px; border-left: 3px solid #b9c4d4; color: #475569; background: #f6f8fb; }
code { font-family: Consolas, monospace; font-size: 9.5pt; background: #f1f3f7; padding: 1px 4px; border-radius: 3px; }
pre { background: #f1f3f7; padding: 8px 10px; overflow-x: hidden; }
pre code { background: none; padding: 0; }
hr { border: 0; border-top: 1px solid #d5dbe4; margin: 16px 0; }
table { border-collapse: collapse; width: 100%; margin: 8px 0; font-size: 9.5pt; }
th, td { border: 1px solid #ccd4e0; padding: 4px 6px; text-align: left; }
th { background: #eef2f8; }
a { color: #2b6cb0; text-decoration: none; }
.pagebreak { page-break-before: always; }
.cover { text-align: center; margin-top: 25vh; }
.cover h1 { border: 0; font-size: 26pt; }
.cover p { color: #64748b; font-size: 11pt; }
.toc a { display: block; margin: 3px 0; }
"""

INLINE = [
    (re.compile(r"`([^`]+)`"), r"<code>\1</code>"),
    (re.compile(r"\*\*([^*]+)\*\*"), r"<strong>\1</strong>"),
    (re.compile(r"(?<!\*)\*([^*]+)\*(?!\*)"), r"<em>\1</em>"),
]


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def inline(t):
    t = esc(t)
    for pat, rep in INLINE:
        t = pat.sub(rep, t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', t)
    return t


def md_to_html(md):
    out = []
    lines = md.split("\n")
    i = 0
    in_code = False
    code = []
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("```"):
            if in_code:
                out.append("<pre><code>%s</code></pre>" % esc("\n".join(code)))
                code, in_code = [], False
            else:
                in_code = True
            i += 1
            continue
        if re.match(r'^\s*<a id="[^"]+"></a>\s*$', line):
            out.append(line.strip())
            i += 1
            continue
        if re.match(r"^\s*<!--.*-->\s*$", line):
            i += 1
            continue
        if in_code:
            code.append(line)
            i += 1
            continue
        if not line.strip():
            i += 1
            continue
        if line.startswith("#"):
            m = re.match(r"(#{1,6})\s+(.*)", line)
            lvl = min(len(m.group(1)), 6)
            out.append("<h%d>%s</h%d>" % (lvl, inline(m.group(2)), lvl))
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,}|_{3,})$", line.strip()):
            out.append("<hr/>")
            i += 1
            continue
        if line.lstrip().startswith(">"):
            buf = []
            while i < len(lines) and lines[i].lstrip().startswith(">"):
                buf.append(lines[i].lstrip()[1:].strip())
                i += 1
            out.append("<blockquote>%s</blockquote>" % inline(" ".join(buf)))
            continue
        if re.match(r"^\s*[-*+]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*[-*+]\s+", lines[i]):
                items.append(re.sub(r"^\s*[-*+]\s+", "", lines[i]))
                i += 1
            out.append("<ul>%s</ul>" % "".join("<li>%s</li>" % inline(x) for x in items))
            continue
        if re.match(r"^\s*\d+[.)]\s+", line):
            items = []
            while i < len(lines) and re.match(r"^\s*\d+[.)]\s+", lines[i]):
                items.append(re.sub(r"^\s*\d+[.)]\s+", "", lines[i]))
                i += 1
            out.append("<ol>%s</ol>" % "".join("<li>%s</li>" % inline(x) for x in items))
            continue
        if line.lstrip().startswith("|"):
            rows = []
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            if len(rows) >= 2 and all(set(c) <= set("-: ") and c for c in rows[1]):
                rows.pop(1)
            head = "<tr>%s</tr>" % "".join("<th>%s</th>" % inline(c) for c in rows[0])
            body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in r) for r in rows[1:])
            out.append("<table>%s%s</table>" % (head, body))
            continue
        buf = []
        while (i < len(lines) and lines[i].strip()
               and not lines[i].startswith(("#", ">"))
               and not re.match(r"^\s*([-*+]\s|\d+[.)]\s|\|)", lines[i])
               and not re.match(r"^(-{3,}|\*{3,}|_{3,})$", lines[i].strip())):
            buf.append(lines[i])
            i += 1
        if buf:
            out.append("<p>%s</p>" % inline(" ".join(buf)))
        else:
            i += 1
    return "\n".join(out)


def build_html():
    files = sorted(f for f in os.listdir(BOOK) if re.match(r"^\d\d-.*\.md$", f))
    total = 0
    for f in files:
        with io.open(os.path.join(BOOK, f), encoding="utf-8") as fh:
            total += sum(1 for line in fh if re.match(r"^####\s+\d+\.\s+", line))
    parts = ["<!doctype html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">",
             "<title>循证个人发展指南</title><style>%s</style></head><body>" % CSS,
             "<div class=\"cover\"><h1>循证个人发展指南</h1>",
             "<p>How to Develop Better · 全书 %d 条</p>" % total,
             "<p>离线导出本 · 由 scripts/build_pdf.py 生成</p></div>",
             "<div class=\"pagebreak\"></div>",
             "<h2>目录</h2><div class=\"toc\">"]
    for f in files:
        title = ""
        with io.open(os.path.join(BOOK, f), encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
        parts.append("<a href=\"#%s\">%s</a>" % (f[:-3].replace(" ", "-"), title))
    parts.append("</div>")
    for f in files:
        with io.open(os.path.join(BOOK, f), encoding="utf-8") as fh:
            md = fh.read()
        parts.append("<div class=\"pagebreak\"></div>")
        parts.append('<div id="%s">' % f[:-3].replace(" ", "-"))
        parts.append(md_to_html(md))
        parts.append("</div>")
    parts.append("</body></html>")
    return "\n".join(parts)


def find_browser():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    for name in ("msedge", "chrome", "chromium"):
        p = shutil.which(name)
        if p:
            return p
    return None


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DIST, "how-to-develop-better.pdf"))
    ap.add_argument("--keep-html", action="store_true")
    args = ap.parse_args()

    if not os.path.isdir(DIST):
        os.makedirs(DIST)
    html = build_html()
    html_path = os.path.join(DIST, "_print.html")
    with io.open(html_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(html)

    browser = find_browser()
    if not browser:
        print("没找到 Edge/Chrome，无法生成 PDF。先用 --keep-html 看 HTML 版。")
        return 1
    if os.path.exists(args.out):
        os.remove(args.out)
    url = "file:///" + html_path.replace("\\", "/")
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-sandbox",
           "--no-pdf-header-footer", "--print-to-pdf=%s" % args.out, url]
    try:
        result = subprocess.run(cmd, timeout=180, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if result.returncode != 0:
            print("浏览器打印失败，退出码 %d；HTML 已在 %s" % (result.returncode, html_path))
            return 1
    except Exception as e:
        print("浏览器打印失败：%s" % e)
        return 1
    if not os.path.exists(args.out):
        print("浏览器没生成 PDF（可能被策略拦了），HTML 已在 %s" % html_path)
        return 1
    if not args.keep_html:
        try:
            os.remove(html_path)
        except OSError:
            pass
    size = os.path.getsize(args.out) // 1024
    print("PDF 已生成：%s（%d KB）" % (args.out, size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
