#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""构建 v1.0 衍生产物

  1) docs/index.html      —— 全书条目的离线检索页（搜索 / 章节 / 证据等级 / 收益 筛选）
  2) book/README.md       —— 「只读这 12 条」入口 + 全书统计
  3) 各章「本章速览」表   —— 按性价比排序的条目速览
  4) 条目锚点 <a id="cNN-MM"> + 跨章「详见第 N 节」改为可点击链接

用法:
    python scripts/build_index.py                 # 全部生成
    python scripts/build_index.py --out /tmp/x.html --no-inject   # 只出检索页，不改章节
    python scripts/build_index.py --check         # 只检查生成物是否最新
"""
from __future__ import annotations

import argparse
import html as html_lib
import io
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
DOCS = os.path.join(ROOT, "docs")

ENTRY_RE = re.compile(r"^####\s+(\d+)\.\s+(.+?)\s*$")
FIELD_RE = re.compile(r"^- \*\*([^*]+)\*\*\s*[：:]\s*(.*)$", re.M)
TAG_RE = re.compile(r"<!--\s*成本标签\s*:\s*(.*?)\s*-->")
GEN_BEGIN = "<!-- BEGIN:GENERATED:速览 -->"
GEN_END = "<!-- END:GENERATED:速览 -->"

COST_ENUM = {
    "钱": {"0": 0, "少": 1, "中": 2, "多": 3},
    "时间": {"少": 0, "中": 1, "多": 2},
    # check.py 的 ENUMS["毅力"] = ("否","中","些","是")；这里按强度排序：否 < 些 < 中 < 是
    "毅力": {"否": 0, "些": 1, "中": 2, "是": 3},
    "收益": {"大": 2, "中": 1, "小": 0},
    "口径": {"时间": 0, "金钱": 1, "健康": 2, "死亡率": 3},
}
GRADE_BONUS = {"A": 1.0, "B": 0.0, "C": -0.5}


def read(p):
    with io.open(p, encoding="utf-8") as fh:
        return fh.read()


def write(p, text):
    d = os.path.dirname(p)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with io.open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def parse(path):
    """解析一个章节文件，返回 (title, entries[], raw_lines)"""
    text = read(path)
    lines = text.split("\n")
    ch = os.path.basename(path)[:2]
    cname = os.path.basename(path)[3:-3]
    title = ""
    for line in lines:
        if line.startswith("# "):
            title = line[2:].strip()
            break
    heads = []
    for i, line in enumerate(lines):
        m = ENTRY_RE.match(line)
        if m:
            heads.append((i, int(m.group(1)), m.group(2)))
    entries = []
    for k, (i, num, ttl) in enumerate(heads):
        end = heads[k + 1][0] if k + 1 < len(heads) else len(lines)
        for j in range(i + 1, end):
            if re.match(r"^#{1,3}\s", lines[j]):
                end = j
                break
        body = "\n".join(lines[i:end])
        fields = {}
        for m in FIELD_RE.finditer(body):
            fields[m.group(1).strip()] = m.group(2).strip()
        tm = TAG_RE.search(body)
        tags = {}
        if tm:
            for kv in tm.group(1).split():
                if "=" in kv:
                    a, b = kv.split("=", 1)
                    tags[a.strip()] = b.strip()
        grade = fields.get("证据等级", "")
        score = (COST_ENUM["收益"].get(tags.get("收益", "中"), 1)
                 - COST_ENUM["钱"].get(tags.get("钱", "中"), 2)
                 - COST_ENUM["时间"].get(tags.get("时间", "中"), 1)
                 - COST_ENUM["毅力"].get(tags.get("毅力", "中"), 1)
                 + GRADE_BONUS.get(grade.strip()[:1], 0.0))
        entries.append({
            "ch": ch, "num": num, "id": "c%s-%02d" % (ch, num),
            "chapter": cname, "chapter_title": title,
            "title": ttl, "fields": fields, "tags": tags,
            "grade": grade.strip()[:1] or "?",
            "score": round(score, 3),
            "anchor": "c%s-%02d" % (ch, num),
        })
    return title, entries, lines


def chapter_files():
    return [os.path.join(BOOK, f) for f in sorted(os.listdir(BOOK))
            if re.match(r"^\d\d-.*\.md$", f)]


def cost_text(tags):
    return "钱=%s 时间=%s 毅力=%s" % (tags.get("钱", "?"), tags.get("时间", "?"), tags.get("毅力", "?"))


def build_index_html(entries):
    data = []
    for e in entries:
        f = e["fields"]
        data.append({
            "id": e["id"], "ch": e["ch"], "chapter": e["chapter"],
            "num": e["num"], "title": e["title"],
            "cost": f.get("成本", ""), "plain": f.get("说人话", ""),
            "gain": f.get("收益", ""), "grade": e["grade"],
            "src": f.get("来源", ""), "note": f.get("备注", ""),
            "tags": e["tags"], "score": e["score"],
            "href": "../book/%02d-%s.md#%s" % (int(e["ch"]), e["chapter"], e["id"]),
        })
    chapters = sorted({e["chapter"] for e in entries})
    chapters = sorted({(e["ch"], e["chapter"]) for e in entries})
    payload = json.dumps({"entries": data}, ensure_ascii=False).replace("</", "<\\/")
    css = """
:root{--bg:#0f1115;--card:#171a21;--fg:#e8eaf0;--mut:#9aa3b2;--acc:#6aa9ff;--A:#57d9a3;--B:#e2b04a;--C:#e2757a;--line:#242833}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 -apple-system,"Segoe UI","Microsoft YaHei",sans-serif}
header{position:sticky;top:0;background:rgba(15,17,21,.94);backdrop-filter:blur(8px);padding:14px 20px;border-bottom:1px solid var(--line);z-index:5}
h1{font-size:17px;margin:0 0 10px}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
input,select,button{background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:8px;padding:7px 11px;font-size:13px}
input[type=search]{flex:1;min-width:220px}
button{cursor:pointer}
main{padding:18px 20px 60px;max-width:1180px;margin:0 auto}
.g{display:grid;grid-template-columns:repeat(auto-fill,minmax(330px,1fr));gap:12px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:13px 15px}
.card h3{margin:0 0 7px;font-size:15px}
.meta{color:var(--mut);font-size:12px;margin-bottom:7px}
.row{margin:5px 0;font-size:13px}
.row b{color:var(--mut);font-weight:600;margin-right:5px}
.tag{display:inline-block;padding:1px 7px;border-radius:20px;font-size:11px;border:1px solid var(--line);margin-right:4px}
.gA{color:var(--A);border-color:var(--A)}.gB{color:var(--B);border-color:var(--B)}.gC{color:var(--C);border-color:var(--C)}
a{color:var(--acc)}
#n{color:var(--mut);font-size:13px;margin:12px 0 0}
"""
    js = """
const D=DATA;const $=s=>document.querySelector(s);
function render(){
 const q=$('#q').value.trim().toLowerCase();
 const ch=$('#ch').value, gr=$('#gr').value, gn=$('#gn').value, cm=$('#cm').value, sc=$('#sc').value;
 const moneyRank={'0':0,'少':1,'中':2,'多':3};
 const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
 let list=D.entries.filter(e=>{
  if(ch&&e.ch!==ch)return false;
  if(gr&&e.grade!==gr)return false;
  if(gn&&(e.tags['收益']||'')!==gn)return false;
  if(cm&&(e.tags['钱']||'')!==cm)return false;
  if(q){const s=(e.title+e.cost+e.plain+e.gain+e.src+e.note+e.chapter).toLowerCase();if(!s.includes(q))return false;}
  return true;});
 if(sc==='score')list.sort((a,b)=>b.score-a.score);
 if(sc==='cheap')list.sort((a,b)=>(moneyRank[a.tags['钱']]??9)-(moneyRank[b.tags['钱']]??9));
 $('#n').textContent=list.length+' 条命中 / 共 '+D.entries.length+' 条';
 $('#g').innerHTML=list.map(e=>`<article class="card">
  <h3><a href="${e.href}">${e.num}. ${esc(e.title)}</a></h3>
  <div class="meta">第 ${e.ch} 节 ${esc(e.chapter)} · <span class="tag g${e.grade}">${e.grade}</span>${e.tags['收益']?`<span class="tag">收益 ${e.tags['收益']}</span>`:''}<span class="tag">${e.tags['钱']==='0'?'不花钱':e.tags['钱']}</span><span class="tag">${e.tags['时间']||''}</span><span class="tag">毅力 ${e.tags['毅力']||''}</span></div>
  <div class="row"><b>成本</b>${esc(e.cost)}</div>
  <div class="row"><b>说人话</b>${esc(e.plain)}</div>
  <div class="row"><b>收益</b>${esc(e.gain)}</div>
  <div class="row"><b>来源</b>${esc(e.src)}</div>
  <div class="row"><b>备注</b>${esc(e.note)}</div>
 </article>`).join('')||'<p class="meta">没有命中的条目</p>';
}
['q','ch','gr','gn','cm','sc'].forEach(id=>{const el=document.getElementById(id);el.addEventListener('input',render);el.addEventListener('change',render);});
render();
"""
    chapters_opt = "".join('<option value="%s">%s</option>' % (
        html_lib.escape(ch, quote=True), html_lib.escape(name)) for ch, name in chapters)
    return """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>循证个人发展指南 · 检索</title>
<style>%s</style></head>
<body>
<header>
 <h1>循证个人发展指南 · 离线检索</h1>
 <div class="bar">
  <input id="q" type="search" placeholder="搜索条目：关键词 / 来源 / 做法…">
  <select id="ch"><option value="">全部章节</option>%s</select>
  <select id="gr"><option value="">全部证据等级</option><option>A</option><option>B</option><option>C</option></select>
  <select id="gn"><option value="">全部收益</option><option>大</option><option>中</option><option>小</option></select>
  <select id="cm"><option value="">全部金钱成本</option><option value="0">0</option><option>少</option><option>中</option><option>多</option></select>
  <select id="sc"><option value="score">按性价比排</option><option value="cheap">按花钱排</option></select>
 </div>
</header>
<main>
 <div id="n"></div>
 <div class="g" id="g"></div>
</main>
<script>const DATA=%s;</script>
<script>%s</script>
</body></html>
""" % (css, chapters_opt, payload, js)


def build_book_readme(entries, by_ch):
    total = len(entries)
    lines = ["# 只读这 12 条", "",
             "> 全部 %d 条不必通读。每章挑性价比最高的一条，一页纸读完主干。" % total, "",
             "读完想深挖，再进各章看「本章速览」。", "",
             "| # | 节 | 只读这一条 | 为什么值得先做 | 成本 | 证据 |",
             "|---|---|---|---|---|---|"]
    for ch in sorted(by_ch):
        lst = sorted(by_ch[ch], key=lambda e: -e["score"])
        if not lst:
            continue
        e = lst[0]
        f = e["fields"]
        lines.append("| %s | %s | [%d. %s](%02d-%s.md#%s) | %s | %s | %s |" % (
            ch, e["chapter"], e["num"], e["title"], int(ch), e["chapter"], e["id"],
            f.get("说人话", ""), cost_text(e["tags"]), e["grade"]))
    lines += ["", "## 全书 %d 条都去哪了" % total, "",
              "| # | 节 | 条数 | 章节 |", "|---|---|---|---|"]
    for ch in sorted(by_ch):
        name = by_ch[ch][0]["chapter"]
        lines.append("| %s | %s | %d | [打开](%02d-%s.md) |" % (ch, name, len(by_ch[ch]), int(ch), name))
    lines += ["", "## 怎么用", "",
              "1. 上面 12 条，挑走 1-2 条落地（一周内见效的那种）",
              "2. 想扩到某个领域 → 进对应章节 → 看「本章速览」表按性价比挑",
              "3. 想知道这条有多硬 → 看条目的**证据等级**与**来源**",
              "", "---", "",
              "> 本页由 `scripts/build_index.py` 生成，改条目即可，别手改本页。"]
    return "\n".join(lines) + "\n"


def build_speed_table(ch, entries):
    rows = ["", GEN_BEGIN, "",
            "## 本章速览", "",
            "> 启发式性价比排序：收益与证据加分，钱 / 时间 / 毅力减分；不是精确 ROI。完整 %d 条在下方，编号即阅读顺序。" % len(entries), "",
            "| # | 条目 | 收益 | 成本 | 证据 |", "|---|---|---|---|---|"]
    for e in sorted(entries, key=lambda x: -x["score"]):
        rows.append("| %d | [%s](#%s) | %s | %s | %s |" % (
            e["num"], e["title"], e["id"], e["tags"].get("收益", "?"),
            cost_text(e["tags"]), e["grade"]))
    rows += ["", GEN_END]
    return "\n".join(rows)


def linkify(text, chapter_files_map):
    """把 '第 N 节' / '第 N 节条目 M' 变成可点击链接（跳过已在链接里的文字）"""
    def repl(m):
        n = int(m.group(1))
        ch = "%02d" % n
        fname = chapter_files_map.get(ch)
        if not fname:
            return m.group(0)
        tail = m.group(2) or ""
        mm = re.match(r"\s*条目\s*(\d+)", tail)
        if mm:
            return "[第 %d 节条目 %s](%s#c%s-%02d)" % (n, mm.group(1), fname, ch, int(mm.group(1)))
        return "[第 %d 节](%s)" % (n, fname)

    # 先摘出已有 markdown 链接，避免二次替换
    parts = re.split(r"(\[[^\]]*\]\([^)]*\))", text)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"第\s*(\d+)\s*节(条目\s*\d+)?", repl, parts[i])
    return "".join(parts)


def inject(path, entries, chapter_files_map, apply_changes):
    text = read(path)
    # 1) 移除旧的生成块
    text = re.sub(r"\n*" + re.escape(GEN_BEGIN) + r".*?" + re.escape(GEN_END) + r"\n*",
                  "\n\n", text, flags=re.S)
    # 2) 移除旧锚点
    text = re.sub(r'<a id="c\d\d-\d\d"></a>\n?', "", text)
    # 3) 交叉引用链接化（只处理 备注 行，避免动链接）
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("- **备注**"):
            lines[i] = linkify(line, chapter_files_map)
    text = "\n".join(lines)
    # 4) 插入速览表：放在章首引言之后（第一个条目前）
    block = build_speed_table(os.path.basename(path)[:2], entries)
    idx = text.find("#### ")
    if idx == -1:
        idx = len(text)
    else:
        # 回退到该条目所在行首
        idx = text.rfind("\n", 0, idx) + 1
    text = text[:idx] + block.lstrip("\n") + "\n" + text[idx:]
    # 5) 插入锚点（放在速览表之后，锚点紧贴条目标题）
    lines = text.split("\n")
    out = []
    ch = os.path.basename(path)[:2]
    for line in lines:
        m = ENTRY_RE.match(line)
        if m:
            out.append('<a id="c%s-%02d"></a>' % (ch, int(m.group(1))))
        out.append(line)
    text = "\n".join(out)
    if not apply_changes:
        return text != read(path)
    write(path, text)
    return True


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(DOCS, "index.html"))
    ap.add_argument("--no-inject", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    files = chapter_files()
    chapter_files_map = {os.path.basename(p)[:2]: os.path.basename(p) for p in files}
    by_ch = {}
    all_entries = []
    for p in files:
        _title, entries, _lines = parse(p)
        by_ch.setdefault(os.path.basename(p)[:2], []).extend(entries)
        all_entries.extend(entries)

    stale = False

    # 1) 检索页
    html = build_index_html(all_entries)
    if args.check:
        if not os.path.exists(args.out) or read(args.out) != html:
            print("docs/index.html 不是最新，跑 python scripts/build_index.py")
            stale = True
    else:
        write(args.out, html)

    # 2) 只读 12 条
    readme = build_book_readme(all_entries, by_ch)
    readme_path = os.path.join(BOOK, "README.md")
    if args.check:
        if not os.path.exists(readme_path) or read(readme_path) != readme:
            print("book/README.md 不是最新，跑 python scripts/build_index.py")
            stale = True
    elif not args.no_inject:
        write(readme_path, readme)

    # 3) 章节注入（速览表 + 锚点 + 链接化）
    if not args.no_inject:
        for p in files:
            _t, entries, _l = parse(p)
            changed = inject(p, entries, chapter_files_map, apply_changes=not args.check)
            if args.check and changed:
                print("%s 的速览 / 锚点 / 交叉链接不是最新" % os.path.relpath(p, ROOT))
                stale = True

    if args.check:
        if not stale:
            print("检索页、只读入口与各章生成块均已最新 ✅")
        return 1 if stale else 0

    if not args.check:
        extra = "（未注入章节）" if args.no_inject else "，各章速览表 + 锚点 + 交叉引用链接"
        print("已生成：检索页 %s（%d 条）、book/README.md（只读 12 条）%s"
              % (os.path.relpath(args.out, ROOT), len(all_entries), extra))
    return 0


if __name__ == "__main__":
    sys.exit(main())
