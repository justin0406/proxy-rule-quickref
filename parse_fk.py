#!/usr/bin/env python3
"""解析 fkingikelee/fkikelee 的 README.md（Loon 插件清单）→ rules-fk.json。"""
import json, os, re

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "README-fkikelee.md")

sec_re = re.compile(r"^##\s*(.+?)（(\d+)）\s*$")
link_re = re.compile(r"\[([^\]]*)\]\((https?://[^)\s]+)\)")

section = ""
items = []
expect = 0
for line in open(SRC, encoding="utf-8"):
    line = line.rstrip("\n")
    m = sec_re.match(line)
    if m:
        section = m.group(1).strip()
        expect += int(m.group(2))
        continue
    if not line.startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 2 or cells[1].startswith("---") or cells[0] in ("名称",):
        continue
    lm = link_re.search(cells[0])
    fm = re.search(r"`([^`]+)`", cells[1])
    if not (lm and fm):
        print("SKIP:", line[:100])
        continue
    name, raw = lm.group(1), lm.group(2)
    stem = fm.group(1).rsplit(".", 1)[0]
    if not raw.endswith(stem + ".lpx"):
        print("MISMATCH:", name, raw, stem)
    install = ""
    im = link_re.search(cells[2]) if len(cells) > 2 else None
    if im:
        install = im.group(2)
    note = cells[3] if len(cells) > 3 else ""
    note = link_re.sub(lambda x: x.group(1), note)
    note = re.sub(r"\*\*|__", "", note).strip()
    items.append({
        "id": "F%d" % (len(items) + 1),
        "name": name,
        "section": section,
        "file": stem + ".lpx",
        "raw": raw,
        "install": install,
        "note": note,
    })

print("items", len(items), "expect", expect)
from collections import Counter
print(Counter(i["section"] for i in items))
print("no install:", sum(1 for i in items if not i["install"]))
print("no note:", sum(1 for i in items if not i["note"]))
print("name dupes:", [k for k, v in Counter(i["name"] for i in items).items() if v > 1][:10])
json.dump(items, open(os.path.join(BASE, "rules-fk.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
