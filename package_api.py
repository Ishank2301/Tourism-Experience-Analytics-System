"""Build the aggregate-only application in an empty directory."""
import sqlite3
import sys
import shutil
from pathlib import Path
from contextlib import closing

target = Path(sys.argv[1])
target.mkdir(parents=True)
for name in ("visits.db", "main.py", "index.html", "app.js", "style.css", "vercel.json", "requirements.txt"):
    shutil.copyfile(Path("hosted") / name, target / name)
with closing(sqlite3.connect(target / "visits.db")) as db:
    assert db.execute("pragma integrity_check").fetchone() == ("ok",)
    assert db.execute("select count(*) from places").fetchone() == (30,)
    assert db.execute("select count(*) from scores").fetchone() == (172,)
    assert {row[0] for row in db.execute("select name from sqlite_master where type='table'")} == {"places","scores"}
