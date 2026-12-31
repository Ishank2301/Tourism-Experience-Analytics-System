"""Import aggregate values only. This database contains no visitor identifiers."""
from pathlib import Path
import json
import sqlite3

root=Path(__file__).resolve().parent
def publish(data, target):
    if not data or len({row["id"] for row in data.values()}) != len(data):
        raise ValueError("Missing or duplicate attraction IDs")
    for name, row in data.items():
        if name in row["scores"] or row["scores"].keys() - data.keys():
            raise ValueError("Invalid attraction link from " + name)
    from contextlib import closing
    with closing(sqlite3.connect(target)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS places(title TEXT PRIMARY KEY, category TEXT,rating REAL,visits INTEGER,mode TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS scores(origin TEXT, dest TEXT, score REAL, PRIMARY KEY(origin,dest))")
        db.execute("DELETE FROM places")
        db.execute("DELETE FROM scores")
        for place,row in data.items():
            db.execute("INSERT INTO places VALUES (?,?,?,?,?)",(place,row['type'],row['average'],row['count'],row['mode']))
            db.executemany("INSERT INTO scores VALUES (?,?,?)",((place,k,v) for k,v in row["scores"].items()))


if __name__ == "__main__":
    data=json.loads((root.parent/"demo/data.js").read_text(encoding="utf8").strip().removeprefix("const data = ").removesuffix(";"))
    publish(data, root / "visits.db")
