# Isolation Levels and Locking: Lost update, and the version check

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE s(id INT, stock INT, version INT)")
db.execute("INSERT INTO s VALUES (1, 10, 1)")
first = second = db.execute("SELECT stock, version FROM s").fetchone()

def save(read):
    cur = db.execute("UPDATE s SET stock = ?, version = version + 1 WHERE id = 1 AND version = ?", (read[0] - 1, read[1]))
    return cur.rowcount

print(save(first), save(second))
print(save(db.execute("SELECT stock, version FROM s").fetchone()), db.execute("SELECT stock FROM s").fetchone())
db.close()

# Output: 1 0, so the second save is refused. After reading again: 1 (8,)
