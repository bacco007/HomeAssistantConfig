"""Local rainfall archive, independent of the Home Assistant Recorder database."""

from contextlib import closing
from pathlib import Path
from sqlite3 import connect

from .rainfall import Rainfall


class Archive:
    def __init__(self, path, zone, dry_minutes):
        self.path = path
        self.zone = zone
        self.dry_minutes = dry_minutes
        self.model = None

    def initialize(self):
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with closing(connect(self.path)) as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS observations "
                       "(minute INTEGER PRIMARY KEY, depth INTEGER NOT NULL, live INTEGER NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS resets (period TEXT PRIMARY KEY, minute INTEGER NOT NULL)")
            db.execute("CREATE TABLE IF NOT EXISTS metadata (key TEXT PRIMARY KEY, value INTEGER NOT NULL)")
        self.rebuild()

    def rebuild(self):
        with closing(connect(self.path)) as db:
            resets = dict(db.execute("SELECT period, minute FROM resets"))
            model = Rainfall(self.zone, self.dry_minutes, resets)
            for bucket, depth, origin in db.execute(
                "SELECT minute, depth, live FROM observations ORDER BY minute"
            ):
                model.add(bucket, depth, estimated=origin < 0)
            self.model = model

    def import_history(self, samples, *, meter=False):
        with closing(connect(self.path)) as db, db:
            before = db.total_changes
            if meter:
                db.executemany("INSERT OR IGNORE INTO observations VALUES (?, ?, -1)", samples)
            else:
                db.executemany(
                    "INSERT INTO observations VALUES (?, ?, 0) "
                    "ON CONFLICT(minute) DO UPDATE SET depth = excluded.depth, live = 0 "
                    "WHERE observations.live < 0", samples
                )
            return db.total_changes - before

    def add_live(self, sample):
        with closing(connect(self.path)) as db, db:
            result = db.execute(
                "INSERT INTO observations VALUES (?, ?, 1) "
                "ON CONFLICT(minute) DO UPDATE SET depth = excluded.depth, live = 1 "
                "WHERE observations.live < 1",
                sample,
            )
            changed = result.rowcount
        if changed:
            if self.model.last is not None and sample[0] <= self.model.last:
                self.rebuild()
            else:
                self.model.add(*sample)

    def reset(self, periods, bucket):
        with closing(connect(self.path)) as db, db:
            db.executemany("INSERT OR REPLACE INTO resets VALUES (?, ?)",
                           ((period, bucket) for period in periods))
        self.rebuild()

    def last_backfill(self):
        with closing(connect(self.path)) as db:
            row = db.execute("SELECT value FROM metadata WHERE key = 'backfill'").fetchone()
            return row[0] if row else None

    def mark_backfill(self, bucket):
        with closing(connect(self.path)) as db, db:
            db.execute("INSERT OR REPLACE INTO metadata VALUES ('backfill', ?)", (bucket,))
