#!/usr/bin/env python3
"""把 wool_scripts 的 README-RULE.md 解析成结构化快查库。"""
import json, re, csv, os
from collections import Counter, defaultdict

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(BASE, "README-RULE.md")

row_re = re.compile(r"^\|\s*(\d+)\s*\|(.*)\|\s*$")
link_re = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")

CLIENTS = ["Loon", "QuanX", "Surge", "Egern"]

rows = []
for line in open(SRC, encoding="utf-8"):
    m = row_re.match(line.strip())
    if not m:
        continue
    idx = int(m.group(1))
    cells = m.group(2).split("|")
    if len(cells) < 5:
        continue
    name = cells[0].strip()
    rec = {"id": idx, "name": name}
    for i, client in enumerate(CLIENTS):
        cell = cells[1 + i]
        links = link_re.findall(cell)
        raw = imp = ""
        for label, url in links:
            if "Raw" in label:
                raw = url
            elif "导入" in label or "import" in label or "install" in url:
                imp = url
        rec[client] = {"raw": raw, "install": imp}
        # 从 raw 链接反推路径信息
        mm = re.search(r"/raw/main/(.+)$", raw)
        if mm:
            path = mm.group(1)
            rec.setdefault("path", {})[client] = path
            parts = path.split("/")
            rec["file"] = parts[-1]
            rec["part"] = parts[-2] if len(parts) >= 2 else ""
    rows.append(rec)

rows.sort(key=lambda r: r["id"])

print("total rows:", len(rows))
print("id gaps:", [i for i in range(1, max(r["id"] for r in rows) + 1) if i not in {r["id"] for r in rows}][:20])
print("dupe ids:", [k for k, v in Counter(r["id"] for r in rows).items() if v > 1][:10])
print("dupe names:", [k for k, v in Counter(r["name"] for r in rows).items() if v > 1][:20])
print("parts:", Counter(r.get("part", "?") for r in rows).most_common())
for c in CLIENTS:
    print(c, "missing raw:", sum(1 for r in rows if not r[c]["raw"]),
          "missing install:", sum(1 for r in rows if not r[c]["install"]))
print("Loon/Surge 文件名不一致:", sum(1 for r in rows if r.get("file") and r["Loon"]["raw"] and r["Surge"]["raw"]
      and r["Loon"]["raw"].rsplit("/", 1)[-1].rsplit(".", 1)[0] != r["Surge"]["raw"].rsplit("/", 1)[-1].rsplit(".", 1)[0]))

with open(os.path.join(BASE, "rules.json"), "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=1)

with open(os.path.join(BASE, "rules.csv"), "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["序号", "名称", "分区", "文件名(不带扩展名)", "Loon_Raw", "Loon_导入", "QuanX_Raw", "QuanX_导入", "Surge_Raw", "Surge_导入", "Egern_Raw", "Egern_导入"])
    for r in rows:
        w.writerow([r["id"], r["name"], r.get("part", ""), r.get("file", "").rsplit(".", 1)[0]] +
                   [r[c][k] for c in CLIENTS for k in ("raw", "install")])
