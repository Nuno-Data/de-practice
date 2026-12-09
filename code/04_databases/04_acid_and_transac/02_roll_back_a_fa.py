# ACID and Transactions: Roll back a failed transfer

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts (id INTEGER PRIMARY KEY, balance INTEGER CHECK (balance >= 0))")
db.executemany("INSERT INTO accounts VALUES (?, ?)", [(1, 100), (2, 50)])
db.commit()

try:
    with db:
        db.execute("UPDATE accounts SET balance = balance + 200 WHERE id = 2")
        db.execute("UPDATE accounts SET balance = balance - 200 WHERE id = 1")
except sqlite3.IntegrityError:
    print("rolled back")
print(db.execute("SELECT balance FROM accounts ORDER BY id").fetchall())

# Output: rolled back, then [(100,), (50,)]
