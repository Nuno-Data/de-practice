# Relational Databases: Use parameters from Python

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE customers (id INTEGER, email TEXT)")
db.execute("INSERT INTO customers VALUES (?, ?)", (1, "ana@example.com"))

unsafe_input = "x' OR '1'='1"
rows = db.execute("SELECT * FROM customers WHERE email = ?", (unsafe_input,)).fetchall()
print(rows)

# Output: [] because the input is treated as a value, not as SQL.
