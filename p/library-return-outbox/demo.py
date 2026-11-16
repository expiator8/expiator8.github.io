import sqlite3

def run(split, fail):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE loan(id TEXT, returned INT);
        INSERT INTO loan VALUES('L7', 0);
        CREATE TABLE outbox(id TEXT PRIMARY KEY);
    """)
    try:
        with db:
            db.execute("UPDATE loan SET returned=1")
            if split:
                db.commit()
            if fail:
                raise RuntimeError("interrupted")
            db.execute("INSERT INTO outbox VALUES('L7')")
    except RuntimeError:
        pass
    row = db.execute("SELECT returned, (SELECT count(*) FROM outbox) FROM loan").fetchone()
    db.close()
    return row

for args in [(True, True), (False, True), (False, False)]:
    print(run(*args))
