# Delivery Semantics: Python: commit data and offset together

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE results (total INTEGER)")
db.execute("CREATE TABLE progress (next_offset INTEGER)")
db.execute("INSERT INTO results VALUES (0)")
db.execute("INSERT INTO progress VALUES (0)")
db.commit()

def process(offset, amount, crash=False):
    with db:
        if offset < db.execute("SELECT next_offset FROM progress").fetchone()[0]:
            return
        db.execute("UPDATE results SET total = total + ?", (amount,))
        if crash:
            raise RuntimeError("crash")
        db.execute("UPDATE progress SET next_offset = ?", (offset + 1,))

try:
    process(0, 20, crash=True)
except RuntimeError:
    pass
process(0, 20)
process(0, 20)
print(db.execute("SELECT total FROM results").fetchone()[0])
db.close()

# Output: 20
