"""Durable, local history for completed reviews."""
from pathlib import Path
from contextlib import contextmanager
import json
import os
import sqlite3


def default_directory():
    if os.name == 'nt':
        return Path(os.environ.get('LOCALAPPDATA', Path.home() / 'AppData' / 'Local')) / 'MergeProof'
    return Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local' / 'share')) / 'mergeproof'


class RunStore:
    def __init__(self, directory):
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.db = directory / 'reviews.sqlite3'
        with self.connect() as conn:
            conn.execute('PRAGMA journal_mode=WAL')
            conn.execute('CREATE TABLE IF NOT EXISTS reviews (id TEXT PRIMARY KEY, at TEXT NOT NULL, title TEXT NOT NULL, repo TEXT NOT NULL, number INTEGER NOT NULL, profile TEXT NOT NULL, head TEXT NOT NULL, payload TEXT NOT NULL)')
            conn.execute('CREATE INDEX IF NOT EXISTS reviews_at ON reviews(at DESC)')
        if os.name != 'nt':
            self.db.chmod(0o600)

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def insert(self, run):
        meta = run['meta']
        payload = json.dumps(run, ensure_ascii=False, separators=(',', ':'))
        with self.connect() as conn:
            conn.execute('INSERT INTO reviews VALUES (?,?,?,?,?,?,?,?)',
                         (run['id'], run['at'], meta['title'], meta['repo'], meta['number'],
                          run['options']['profile'], meta['head'][:8], payload))

    def history(self, page=1, size=30):
        with self.connect() as conn:
            rows = conn.execute('SELECT id, at, title, repo, number, profile, head FROM reviews ORDER BY at DESC, id DESC LIMIT ? OFFSET ?',
                                (size, (page-1)*size)).fetchall()
        return [dict(row) for row in rows]

    def get(self, review_id):
        with self.connect() as conn:
            row = conn.execute('SELECT payload FROM reviews WHERE id=?', (review_id,)).fetchone()
        if not row:
            raise KeyError(review_id)
        return json.loads(row['payload'])

    def clear(self):
        with self.connect() as conn:
            conn.execute('DELETE FROM reviews')
