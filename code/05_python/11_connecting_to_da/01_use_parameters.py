# Connecting to Databases: Use parameters and a transaction

import sqlite3
from contextlib import closing

with closing(sqlite3.connect(":memory:")) as db:
    db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL)")
    with db:
        db.executemany("INSERT INTO orders VALUES (?, ?)", [(1, 20), (2, 30)])
    print(db.execute("SELECT SUM(total) FROM orders WHERE id >= ?", (1,)).fetchone()[0])

# Output: 50.0
