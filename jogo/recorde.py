import sqlite3
from contextlib import closing
from pathlib import Path


RECORD_FILE = Path.home() / ".cobrita" / "recorde.sqlite3"


def load_record():
    uri = f"{RECORD_FILE.as_uri()}?mode=ro"
    try:
        with closing(sqlite3.connect(uri, uri=True, timeout=0.1)) as database:
            row = database.execute("SELECT points FROM record WHERE id = 1").fetchone()
    except sqlite3.Error:
        return 0
    return row[0] if row else 0


def save_record(points):
    RECORD_FILE.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(RECORD_FILE, timeout=0.1)) as database, database:
        database.execute(
            "CREATE TABLE IF NOT EXISTS record (id INTEGER PRIMARY KEY, points INTEGER NOT NULL)"
        )
        updated = database.execute(
            """
            INSERT INTO record (id, points) VALUES (1, ?)
            ON CONFLICT (id) DO UPDATE SET points = excluded.points
            WHERE excluded.points > record.points
            """,
            (points,),
        )
        record = database.execute("SELECT points FROM record WHERE id = 1").fetchone()[0]
        return record, updated.rowcount > 0
