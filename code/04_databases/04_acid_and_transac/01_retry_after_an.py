# ACID and Transactions: Retry after an unknown commit

import sqlite3

db = sqlite3.connect(":memory:")
db.executescript("""
CREATE TABLE account(id TEXT PRIMARY KEY, balance INT CHECK (balance >= 0));
CREATE TABLE done(op TEXT PRIMARY KEY);
INSERT INTO account VALUES ('A', 100), ('B', 0);
""")

def transfer(op, amount):
    try:
        with db:
            db.execute("INSERT INTO done VALUES (?)", (op,))
            db.execute("UPDATE account SET balance = balance + ? WHERE id = 'B'", (amount,))
            db.execute("UPDATE account SET balance = balance - ? WHERE id = 'A'", (amount,))
        return "applied"
    except sqlite3.IntegrityError as error:
        return "rejected: " + str(error).split(" ")[0]

print(transfer("op1", 60), transfer("op1", 60), transfer("op2", 60))
print(db.execute("SELECT * FROM account").fetchall())
db.close()

# Output: applied, rejected: UNIQUE, rejected: CHECK, and balances A 40 and B 60. In the third call B had already been increased, and the rollback removed it.
