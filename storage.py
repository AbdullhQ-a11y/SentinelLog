"""Persist normalized snapshots only when requested by the analyst."""
import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path.home() / '.sentinellog' / 'history.sqlite3'


def history(case=None, number=None, path=DB):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS cases(
            id INTEGER PRIMARY KEY, created TEXT DEFAULT CURRENT_TIMESTAMP,
            name TEXT, total INTEGER, payload TEXT)""")
        if case is not None:
            cursor = db.execute('INSERT INTO cases(name,total,payload) VALUES(?,?,?)',
                                (case['name'][:120], len(case['events']), json.dumps(case)))
            return {'id': cursor.lastrowid}
        if number is not None:
            row = db.execute('SELECT payload FROM cases WHERE id=?', (number,)).fetchone()
            if row is None:
                raise ValueError
            return json.loads(row[0])
        return db.execute('SELECT id,created,name,total FROM cases ORDER BY id DESC LIMIT 50').fetchall()

