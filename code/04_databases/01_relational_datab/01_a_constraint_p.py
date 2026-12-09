# Relational Databases: A constraint protects every path

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("PRAGMA foreign_keys = ON")
db.executescript("""
CREATE TABLE customer(id INTEGER PRIMARY KEY);
CREATE TABLE orders(id INTEGER PRIMARY KEY, cid INTEGER NOT NULL REFERENCES customer(id),
    total NUMERIC CHECK (total >= 0));
INSERT INTO customer VALUES (1);
""")
for row in [(1, 1, 20), (2, 99, 20), (3, 1, -5)]:
    try:
        db.execute("INSERT INTO orders VALUES (?, ?, ?)", row)
        print(row, "ok")
    except sqlite3.IntegrityError as error:
        print(row, error)
db.close()

# Output: (1, 1, 20) ok, then FOREIGN KEY constraint failed, then CHECK constraint failed: total >= 0
