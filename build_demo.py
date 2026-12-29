"""Generate aggregate-only visitor overlap and attraction statistics."""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).resolve().parent
ratings = defaultdict(list)
modes = defaultdict(Counter)
visitors = defaultdict(set)
types = {}
with (base / "models/master_df.csv").open(encoding="utf-8-sig") as source:
    for row in csv.DictReader(source):
        name = row["Attraction"].strip()
        if name and row["UserId"] and row["Rating"]:
            ratings[name].append(float(row["Rating"]))
            modes[name][row["VisitModeLabel"]] += 1
            visitors[name].add(row["UserId"])
            types[name] = row["AttractionType"]

catalog = {}
for name in sorted(ratings):
    audience = visitors[name]
    if len(audience) < 10:
        continue
    scores = {}
    for target, other in visitors.items():
        shared = len(audience & other)
        if target != name and shared >= 10:
            scores[target] = round(shared / (len(audience) * len(other)) ** 0.5, 5)
    catalog[name] = {
        "average": round(sum(ratings[name]) / len(ratings[name]), 2),
        "count": len(ratings[name]),
        "type": types[name],
        "mode": modes[name].most_common(1)[0][0],
        "scores": scores,
    }

assert len(catalog) >= 2
(base / "demo/data.js").write_text(
    "const data = " + json.dumps(catalog, ensure_ascii=False, indent=2) + ";\n",
    encoding="utf-8",
)
