#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""循证个人发展指南 — 结构与口径校验器

用法:
    python scripts/check.py                # 全量校验，失败退出码 1
    python scripts/check.py --warn-only    # 只报告，不改退出码
    python scripts/check.py --json         # 机器可读输出
    python scripts/check.py --min-per-chapter 15   # 覆盖每章条数门槛

校验项（与 CHANGELOG / CONTRIBUTING 同步）:
  C1 条目字段齐全      C2 成本标签枚举合法     C3 证据等级 ∈ {A,B,C}
  C4 A 级来源必须带年份  C5 章内编号连续        C6 跨章标题不重复
  C7 README 声明条数与实际一致              C8 本地链接与锚点有效
  C9 每章条数达标                          C10 条目标题层级统一为 ####
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")

ENTRY_RE = re.compile(r"^(#{2,4})\s+(\d+)\.\s+(.+?)\s*$")
CHAPTER_RE = re.compile(r"^(\d\d)-(.+)\.md$")
YEAR_RE = re.compile(r"(19|20)\d{2}")

# 统一后的成本标签枚举（README 模板与正文一致的唯一口径）
ENUMS = {
    "钱": ("0", "少", "中", "多"),
    "时间": ("少", "中", "多"),
    "毅力": ("否", "中", "些", "是"),
    "收益": ("大", "中", "小"),
    "口径": ("时间", "金钱", "健康", "死亡率"),
}
TAG_RE = re.compile(r"<!--\s*成本标签\s*:\s*(.*?)\s*-->")
GRADE_RE = re.compile(r"\*\*证据等级\*\*\s*[：:]\s*([ABC])")
FIELD_RE = re.compile(r"^-\s*\*\*(.+?)\*\*\s*[：:]\s*(.*)$", re.M)

REQUIRED_FIELDS = ("成本", "说人话", "收益", "证据等级", "来源", "备注")

errors: list[str] = []
warnings: list[str] = []
stats: OrderedDict = OrderedDict()


def err(msg: str) -> None:
    errors.append(msg)


def warn(msg: str) -> None:
    warnings.append(msg)


def read(path: str) -> str:
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def parse_entries(path: str):
    """返回 [(level, number, title, body, lineno)]，条目边界=下一个同级或更高级标题"""
    text = read(path)
    lines = text.split("\n")
    heads = []
    for i, line in enumerate(lines):
        m = ENTRY_RE.match(line)
        if m:
            heads.append((i, m))
    out = []
    for k, (i, m) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        # 遇到下一个非条目标题（章内小节）也截断
        for j in range(i + 1, end):
            if re.match(r"^#{1,4}\s", lines[j]) and not ENTRY_RE.match(lines[j]):
                end = j
                break
        out.append((m.group(1), int(m.group(2)), m.group(3), "\n".join(lines[i:end]), i + 1))
    return out


def check_chapter(path: str, name: str, min_per_chapter: int):
    entries = parse_entries(path)
    ch = os.path.basename(path)[:2]
    stats.setdefault(ch, {"count": 0, "grades": Counter(), "titles": [], "missing_fields": 0})
    st = stats[ch]
    st["count"] = len(entries)

    if not entries:
        err(f"{name}: 没有解析到任何条目")
        return entries

    # C10 标题层级统一
    for level, num, title, _body, line in entries:
        if level != "####":
            err(f"{name}:{line} C10 条目标题层级是 {level}，全书统一用 ####")

    # C5 编号连续
    nums = [e[1] for e in entries]
    if nums != list(range(1, len(nums) + 1)):
        err(f"{name}: C5 条目编号不连续 -> {nums}")

    # C9 每章条数
    if len(entries) < min_per_chapter:
        err(f"{name}: C9 只有 {len(entries)} 条，低于门槛 {min_per_chapter} 条")

    for level, num, title, body, line in entries:
        tag = f"{name}#{num}"
        st["titles"].append(title)

        # C1 字段齐全
        fields = {m.group(1).strip(): m.group(2).strip() for m in FIELD_RE.finditer(body)}
        missing = [f for f in REQUIRED_FIELDS if f not in fields]
        if missing:
            st["missing_fields"] += 1
            err(f"{tag}: C1 缺少字段 {', '.join(missing)}（{title[:24]}）")
        for f, v in fields.items():
            if not v:
                err(f"{tag}: C1 字段 {f} 为空（{title[:24]}）")

        # C3 证据等级
        g = GRADE_RE.search(body)
        if not g:
            err(f"{tag}: C3 证据等级缺失或格式不对（应为 **证据等级**：A/B/C）")
        else:
            st["grades"][g.group(1)] += 1
            # C4 A 级必须可查（带年份）
            if g.group(1) == "A":
                src = fields.get("来源", "")
                if not YEAR_RE.search(src):
                    err(f"{tag}: C4 A 级来源缺年份，不可查 -> 「{src[:60]}」")

        # C2 成本标签枚举
        tm = TAG_RE.search(body)
        if not tm:
            err(f"{tag}: C2 缺少 <!-- 成本标签: ... --> 注释")
        else:
            got = {}
            for kv in tm.group(1).split():
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    got[k.strip()] = v.strip()
            for dim, allowed in ENUMS.items():
                if dim not in got:
                    err(f"{tag}: C2 成本标签缺维度 {dim}")
                elif got[dim] not in allowed:
                    err(f"{tag}: C2 成本标签 {dim}={got[dim]} 非法，允许 {'/'.join(allowed)}")
            if "收益" in fields and "收益" in got and fields["收益"] != "":
                pass  # 自由文本，标签为准

    # C6 跨章标题重复（跨文件在 main 里做）
    return entries


def check_links():
    """C8: 本地 markdown 链接目标存在；同文件锚点存在"""
    files = [os.path.join(BOOK, f) for f in sorted(os.listdir(BOOK)) if CHAPTER_RE.match(f)]
    files.append(os.path.join(ROOT, "README.md"))
    anchor_cache: dict[str, set] = {}

    def anchors_of(path: str) -> set:
        if path not in anchor_cache:
            text = read(path)
            a = set()
            for m in re.finditer(r'<a\s+id="([^"]+)"', text):
                a.add(m.group(1))
            for line in text.split("\n"):
                m = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
                if m:
                    slug = re.sub(r"[^\w一-鿿\- ]", "", m.group(1)).strip().replace(" ", "-").lower()
                    a.add(slug)
            anchor_cache[path] = a
        return anchor_cache[path]

    link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")
    for f in files:
        text = read(f)
        for m in link_re.finditer(text):
            target = m.group(2).strip()
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            base = os.path.dirname(f)
            if "#" in target:
                path_part, frag = target.split("#", 1)
            else:
                path_part, frag = target, ""
            path_part = path_part.strip()
            if path_part:
                resolved = os.path.normpath(os.path.join(base, path_part))
                if not os.path.exists(resolved):
                    err(f"{os.path.relpath(f, ROOT)}: C8 链接目标不存在 -> {target}")
                    continue
            else:
                resolved = f
            if frag and resolved in [x for x in files]:
                if frag not in anchors_of(resolved):
                    err(f"{os.path.relpath(f, ROOT)}: C8 锚点不存在 -> {target}")


def check_readme_counts(actual_total: int, per_chapter: dict):
    """C7: README 里声明的总条数与各章条数要和实际一致"""
    p = os.path.join(ROOT, "README.md")
    if not os.path.exists(p):
        err("README.md 不存在")
        return
    text = read(p)
    if not re.search(r"\b%d\s*条总\b" % actual_total, text) and not re.search(r"%d\s*条" % actual_total, text):
        err(f"C7 README 声明的总条数与实际 {actual_total} 条不一致（README 里找不到 “{actual_total} 条”）")
    table = re.findall(r"\|\s*(\d+)\s*\|\s*(不要瞎[^|]+?)\s*\|\s*([^|]*?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", text)
    listed = {"%02d" % int(row[0]) for row in table}
    missing = sorted(set(per_chapter) - listed)
    if missing:
        err(f"C7 README 目录表缺少章节或未正确解析: {', '.join(missing)}")
    for num, cname, _desc, cur, gap in table:
        ch = "%02d" % int(num)
        if ch in per_chapter and per_chapter[ch] != int(cur):
            err(f"C7 README 目录表第 {num} 节写 {cur} 条，实际 {per_chapter[ch]} 条")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--warn-only", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--min-per-chapter", type=int, default=20)
    args = ap.parse_args()

    if not os.path.isdir(BOOK):
        print("找不到 book/ 目录", file=sys.stderr)
        return 2

    chapters = []
    for f in sorted(os.listdir(BOOK)):
        if CHAPTER_RE.match(f):
            chapters.append(os.path.join(BOOK, f))
    if not chapters:
        err("book/ 下没有章节文件")

    all_titles: dict[str, list] = {}
    per_chapter: dict[str, int] = {}
    for path in chapters:
        name = os.path.basename(path)
        entries = check_chapter(path, name, args.min_per_chapter)
        ch = name[:2]
        per_chapter[ch] = len(entries)
        for level, num, title, _b, _l in entries:
            all_titles.setdefault(title, []).append("%s#%d" % (ch, num))

    # C6 跨章标题重复
    for title, where in all_titles.items():
        if len(where) > 1:
            err(f"C6 标题重复 {len(where)} 次：{title[:28]} -> {', '.join(where)}")

    check_links()
    total = sum(per_chapter.values())
    check_readme_counts(total, per_chapter)

    grades = Counter()
    for ch, st in stats.items():
        grades.update(st["grades"])

    if args.json:
        print(json.dumps({
            "ok": not errors,
            "total": total,
            "perChapter": per_chapter,
            "grades": dict(grades),
            "errors": errors,
            "warnings": warnings,
        }, ensure_ascii=False, indent=2))
        return 0 if (not errors or args.warn_only) else 1

    print("循证个人发展指南 — 结构校验")
    print("-" * 56)
    for ch in sorted(per_chapter):
        st = stats.get(ch, {})
        g = st.get("grades", Counter())
        print("  第 %s 节  %2d 条   证据 A%d / B%d / C%d" %
              (ch, per_chapter[ch], g.get("A", 0), g.get("B", 0), g.get("C", 0)))
    print("-" * 56)
    print("  合计 %d 条   证据分布 A%d / B%d / C%d" % (total, grades["A"], grades["B"], grades["C"]))
    if warnings:
        print("\n警告 %d 条:" % len(warnings))
        for w in warnings:
            print("  ⚠ " + w)
    if errors:
        print("\n错误 %d 条:" % len(errors))
        for e in errors:
            print("  ✗ " + e)
        print("\n结果: 不通过")
        return 0 if args.warn_only else 1
    print("\n结果: 全部通过 ✅")
    return 0


if __name__ == "__main__":
    sys.exit(main())
