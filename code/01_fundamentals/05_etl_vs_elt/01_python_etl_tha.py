# ETL vs ELT: Python: ETL that masks before loading

import hashlib, hmac, sqlite3

# Demo key only. Load a real key from a secrets manager.
key = b"demo-only"

def pseudonymize(email):
    return hmac.new(key, email.lower().encode(), hashlib.sha256).hexdigest()

source = [(1, "Ana@example.com", 20.0), (2, "ana@example.com", 30.0)]
rows = [(oid, pseudonymize(email), total) for oid, email, total in source]

with sqlite3.connect(":memory:") as db:
    db.execute("CREATE TABLE orders (order_id INTEGER, customer_hash TEXT, total REAL)")
    db.executemany("INSERT INTO orders VALUES (?, ?, ?)", rows)
    print(db.execute("SELECT COUNT(DISTINCT customer_hash) FROM orders").fetchone())

# Output: (1,) because both emails represent the same customer.
