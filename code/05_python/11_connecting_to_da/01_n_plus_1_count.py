# Connecting to Databases: N plus 1, counted

import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("CREATE TABLE c(id, name); CREATE TABLE o(id, cid);")
db.executemany("INSERT INTO c VALUES (?, ?)", [(i, f"c{i}") for i in range(10)])
db.executemany("INSERT INTO o VALUES (?, ?)", [(i, i % 10) for i in range(100)])
queries = []
db.set_trace_callback(queries.append)
for oid, cid in db.execute("SELECT id, cid FROM o").fetchall():
    db.execute("SELECT name FROM c WHERE id = ?", (cid,)).fetchone()
first = len(queries)
db.execute("SELECT o.id, c.name FROM o JOIN c ON c.id = o.cid").fetchall()
print(first, len(queries) - first)
db.close()

# Output: 101 queries against 1
