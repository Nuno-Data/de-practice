# Indexes: B-Tree, Hash, LSM: The order of columns decides

import sqlite3

db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE t(country, city, day, total)")
db.execute("CREATE INDEX ix ON t(country, city, day)")
for where in ["country = 'PT' AND city = 'Porto'", "city = 'Porto'"]:
    plan = db.execute(f"EXPLAIN QUERY PLAN SELECT total FROM t WHERE {where}").fetchone()[3]
    print(plan.split(" ")[0])
db.close()

# Output: SEARCH, then SCAN. The index does not help for the city alone.
