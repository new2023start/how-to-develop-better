#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""同步 README 里的条数与进度（自动块）

用法: python scripts/sync_readme.py [--check]
  --check 只校验不写入，README 与实际条数不一致时退出码 1
"""
from __future__ import annotations

import argparse
import io
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
README = os.path.join(ROOT, "README.md")
ENTRY_RE = re.compile(r"^#{2,4}\s+\d+\.\s+")
TARGET_PER_CHAPTER = 20


def counts():
    out = {}
    for f in sorted(os.listdir(BOOK)):
        if not re.match(r"^\d\d-.*\.md$", f):
            continue
        with io.open(os.path.join(BOOK, f), encoding="utf-8") as fh:
            out[f[:2]] = sum(1 for line in fh if ENTRY_RE.match(line))
    return out


def build_progress(cnt):
    total = sum(cnt.values())
    done = sum(1 for v in cnt.values() if v >= TARGET_PER_CHAPTER)
    lines = [
        "<!-- AUTO:PROGRESS -->",
        "- ✅ **v1.0**：12 节各 ≥%d 条（当前 %d 节达标，共 **%d 条**） + 只读 12 条入口 + 章内速览 + 检索页 + PDF + AI skill"
        % (TARGET_PER_CHAPTER, done, total),
        "<!-- /AUTO:PROGRESS -->",
    ]
    return "\n".join(lines)


def build_table(cnt):
    with io.open(README, encoding="utf-8") as fh:
        text = fh.read()
    rows = re.findall(r"^\|\s*(\d+)\s*\|\s*(不要瞎[^|]+?)\s*\|([^|]*)\|.*$", text, re.M)
    out = []
    for num, name, desc in rows:
        ch = "%02d" % int(num)
        cur = cnt.get(ch, 0)
        gap = max(0, TARGET_PER_CHAPTER - cur)
        out.append("| %s | %s |%s| %d | %d |" % (num, name, desc.rstrip(), cur, gap))
    return "\n".join(out)


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    cnt = counts()
    with io.open(README, encoding="utf-8") as fh:
        text = fh.read()

    new_text = re.sub(
        r"<!-- AUTO:PROGRESS -->.*?<!-- /AUTO:PROGRESS -->",
        lambda _m: build_progress(cnt).replace("\\", "\\\\"),
        text,
        flags=re.S,
    )
    total = sum(cnt.values())
    new_text = re.sub(r"\d+ 条不必通读", "%d 条不必通读" % total, new_text)
    new_text = re.sub(r"\*\*Q：\d+ 条我读不完", "**Q：%d 条我读不完" % total, new_text)
    new_text = re.sub(r"(\| v1\.0 \| )\d+( 条成书)", r"\g<1>%d\g<2>" % total, new_text)
    lines = new_text.split("\n")
    for i, line in enumerate(lines):
        if re.match(r"^\|\s*\d+\s*\|\s*不要瞎", line):
            m = re.match(r"^\|\s*(\d+)\s*\|\s*(不要瞎[^|]+?)\s*\|(.*?)\|.*$", line)
            if not m:
                continue
            ch = "%02d" % int(m.group(1))
            cur = cnt.get(ch, 0)
            gap = max(0, TARGET_PER_CHAPTER - cur)
            lines[i] = "| %s | %s |%s| %d | %d |" % (
                m.group(1), m.group(2), m.group(3).rstrip(), cur, gap)
    new_text = "\n".join(lines)

    if args.check:
        if new_text != text:
            print("README 与实际条数不一致，跑 python scripts/sync_readme.py")
            return 1
        print("README 条数与实际一致 ✅")
        return 0

    if new_text != text:
        with io.open(README, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(new_text)
        print("README 已同步：合计 %d 条" % sum(cnt.values()))
    else:
        print("README 无需改动")
    return 0


if __name__ == "__main__":
    sys.exit(main())
