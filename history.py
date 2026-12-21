"""Local report history. Stores report metadata by default, not submitted code."""
import json
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

@contextmanager
def connect():
    path=Path(os.environ.get("CODELENS_DB",Path(__file__).parent/"data"/"reviews.db"))
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path,timeout=10)
    db.execute("CREATE TABLE IF NOT EXISTS reviews(id INTEGER PRIMARY KEY, created TEXT NOT NULL, label TEXT NOT NULL, report TEXT NOT NULL)")
    try:
        with db: yield db
    finally: db.close()

def save(label,report):
    # Do not retain example source/AI response in history: both may contain private information.
    public={k:report[k] for k in ("valid","findings","functions","complexity","metrics")}
    # Function names and analysis may contain identifiers; history is opt-in.
    with connect() as db:
        cursor=db.execute("INSERT INTO reviews(created,label,report) VALUES(?,?,?)",(datetime.now(timezone.utc).isoformat(),label,json.dumps(public)))
        db.execute("DELETE FROM reviews WHERE id NOT IN (SELECT id FROM reviews ORDER BY id DESC LIMIT 100)")
        return cursor.lastrowid

def list_reviews():
    with connect() as db:
        return [{"id":i,"created":t,"label":l,**json.loads(r)} for i,t,l,r in db.execute("SELECT id,created,label,report FROM reviews ORDER BY id DESC LIMIT 100")]

def delete(review_id):
    with connect() as db:
        return db.execute("DELETE FROM reviews WHERE id=?",(review_id,)).rowcount > 0
