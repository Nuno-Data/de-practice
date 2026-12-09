# Delivery Semantics: Crash between effect and commit

import sqlite3

def consume(db, log, crash_after=None, atomic=False):
    start = db.execute("SELECT next FROM pos").fetchone()[0]
    for offset in range(start, len(log)):
        db.execute("UPDATE total SET v = v + ?", (log[offset],))
        if not atomic:
            db.commit()
        if offset == crash_after:
            db.rollback()
            return
        db.execute("UPDATE pos SET next = ?", (offset + 1,))
        db.commit()

for atomic in (False, True):
    db = sqlite3.connect(":memory:")
    db.executescript("CREATE TABLE total(v); CREATE TABLE pos(next); INSERT INTO total VALUES (0); INSERT INTO pos VALUES (0);")
    consume(db, [10, 20, 30], crash_after=1, atomic=atomic)
    consume(db, [10, 20, 30], atomic=atomic)
    print(atomic, db.execute("SELECT v FROM total").fetchone()[0])
    db.close()

# Output: False 80, then True 60. Storing result and position together counts each event once.
