# Connecting to Databases: Return named columns

import sqlite3

db = sqlite3.connect(":memory:")
db.row_factory = sqlite3.Row
row = db.execute("SELECT 1 AS id, 'Porto' AS city").fetchone()
print(dict(row))
db.close()

# Output: {'id': 1, 'city': 'Porto'}
