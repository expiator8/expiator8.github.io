"""Run with python3 hold.py. Only a temporary SQLite file is used."""
import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

CLAIM = """UPDATE seats SET state='held', hold_id=?, expires_at=?
           WHERE show_id=7 AND seat='A12'"""
GUARD = " AND (state='free' OR (state='held' AND expires_at<=?))"
CONFIRM = """UPDATE seats SET state='sold'
             WHERE show_id=7 AND seat='A12' AND state='held'
               AND hold_id=? AND expires_at>?"""


def race(path, db, pool, guarded):
    db.execute("UPDATE seats SET state='free', hold_id=NULL, expires_at=NULL")
    ready = Barrier(2, timeout=10)

    def contender(token):
        with closing(sqlite3.connect(path, isolation_level=None)) as conn:
            # Both reads finish before either connection attempts a write.
            state, = conn.execute("SELECT state FROM seats").fetchone()
            assert state == "free"
            ready.wait()
            if guarded:
                return conn.execute(CLAIM + GUARD, (token, 300, 0)).rowcount
            return conn.execute(CLAIM, (token, 300)).rowcount

    return sum(pool.map(contender, ("H1", "H2")))


def main():
    with TemporaryDirectory() as tmp, ThreadPoolExecutor(max_workers=2) as pool:
        path = Path(tmp) / "tickets.db"
        with closing(sqlite3.connect(path, isolation_level=None)) as db:
            db.execute("""CREATE TABLE seats(show_id INTEGER, seat TEXT,
                          state TEXT, hold_id TEXT, expires_at INTEGER,
                          PRIMARY KEY(show_id, seat))""")
            db.execute("INSERT INTO seats VALUES(7,'A12','free',NULL,NULL)")
            for guarded in (False, True):
                results = [race(path, db, pool, guarded) for _ in range(100)]
                assert results == [1 if guarded else 2] * 100
                print("guarded" if guarded else "unguarded",
                      "successful writes:", sum(results), "double wins:", results.count(2))

            # Separate fixture, seconds elapsed since the first hold.
            db.execute("UPDATE seats SET state='held', hold_id='H1', expires_at=300")
            changes = [
                db.execute(CLAIM + GUARD, ("H2", 599, 299)).rowcount,
                db.execute(CONFIRM, ("H1", 300)).rowcount,
                db.execute(CLAIM + GUARD, ("H2", 600, 300)).rowcount,
                db.execute(CONFIRM, ("H1", 301)).rowcount,
                db.execute(CONFIRM, ("H2", 302)).rowcount,
                db.execute(CLAIM + GUARD, ("H3", 901, 601)).rowcount,
            ]
            assert changes == [0, 0, 1, 0, 1, 0]
            assert db.execute("SELECT state,hold_id FROM seats").fetchone() == ("sold", "H2")
            print("expiry checks:", changes, "final: sold H2")


if __name__ == "__main__":
    main()
