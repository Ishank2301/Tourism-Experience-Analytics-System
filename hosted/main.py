import sqlite3
from contextlib import closing
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse

root = Path(__file__).resolve().parent
app = FastAPI()


def connect():
    return sqlite3.connect((root / "visits.db").as_uri()+"?mode=ro&immutable=1", uri=True)


@app.get("/")
def home():
    return FileResponse(root / "index.html")


@app.get("/style.css")
def css():
    return FileResponse(root / "style.css")


@app.get("/app.js")
def script():
    return FileResponse(root / "app.js")


@app.get("/api/health")
def health():
    with closing(connect()) as db:
        return {"status":"ok","attractions":db.execute("SELECT count(*) FROM places").fetchone()[0]}


@app.get("/api/places")
def listing():
    with closing(connect()) as db:
        return [r[0] for r in db.execute("SELECT title FROM places ORDER BY visits DESC, title")]


@app.get("/api/recommend")
def lookup(place: str = Query(max_length=300), mode: int = Query(default=0, ge=0, le=2)):
    with closing(connect()) as db:
        source=db.execute("SELECT category,rating,visits,mode FROM places WHERE title=?", (place,)).fetchone()
        if not source:
            raise HTTPException(404,"Unknown attraction")
        query = """SELECT p.title, CASE ? WHEN 2 THEN p.rating
              WHEN 1 THEN 0.7*s.score + 0.3*(p.category=?) ELSE s.score END AS rank
              FROM scores s JOIN places p ON p.title=s.dest WHERE s.origin=?
              ORDER BY rank DESC, p.title LIMIT 5"""
        return dict(profile=source,matches=db.execute(query,(mode,source[0],place)).fetchall())
