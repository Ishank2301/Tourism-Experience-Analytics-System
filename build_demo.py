"""Build a visitor-overlap catalog keyed internally by stable attraction IDs."""
import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

base = Path(__file__).resolve().parent


def build(rows):
    metadata, visits = {}, defaultdict(dict)
    for row in rows:
        key = row["AttractionId"].strip()
        name = row["Attraction"].strip()
        user = row["UserId"].strip()
        raw = row["Rating"].strip()
        if not key or not name or not user or not raw:
            continue
        rating = float(raw)
        if not math.isfinite(rating) or not 0 <= rating <= 5:
            raise ValueError("Invalid attraction rating")
        attrs = (name, row["AttractionType"].strip())
        if metadata.setdefault(key, attrs) != attrs:
            raise ValueError("Inconsistent attraction category or title for " + key)
        # One vote per visitor and place. The latest transaction breaks ties.
        item = (int(row["TransactionId"]), rating, row["VisitModeLabel"])
        visits[key][user] = max(item, visits[key].get(user, item))

    eligible = sorted(key for key in visits if len(visits[key]) >= 10)
    frequency = Counter(metadata[k][0] for k in eligible)

    def label(k):
        name = metadata[k][0]
        return name if frequency[name] == 1 else f"{name} [{k}]"

    output = {}
    for key in eligible:
        audience = visits[key]
        weights = {}
        for other in eligible:
            if other == key:
                continue
            shared = len(audience.keys() & visits[other].keys())
            if shared >= 10:
                weights[label(other)] = round(shared / math.sqrt(len(audience) * len(visits[other])), 5)
        if label(key) in output:
            raise ValueError("Ambiguous display label")
        values = list(audience.values())
        modes = Counter(row[2] for row in values)
        output[label(key)] = dict(id=key, average=round(math.fsum(row[1] for row in values) / len(values), 2),
                                  count=len(values), type=metadata[key][1],
                                  mode=min(modes, key=lambda x: (-modes[x], x)), scores=weights)
    return output


if __name__ == "__main__":
    with (base / "models/master_df.csv").open(encoding="utf-8-sig") as source:
        data = build(csv.DictReader(source))
    if len(data) < 2:
        raise ValueError("Too few attractions to publish")
    (base / "demo/data.js").write_text(
        "const data = " + json.dumps(data, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
