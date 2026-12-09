# Connecting to Databases: Read in batches

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE numbers (n INTEGER)")
db.executemany("INSERT INTO numbers VALUES (?)", [(n,) for n in range(5)])
cursor = db.execute("SELECT n FROM numbers ORDER BY n")
while rows := cursor.fetchmany(2):
    print([row[0] for row in rows])
db.close()

# Output: [0, 1], [2, 3], [4]
