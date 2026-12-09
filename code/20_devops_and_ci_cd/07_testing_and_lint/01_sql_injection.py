# Testing and Linting in CI: SQL injection risk a linter flags

import duckdb

con = duckdb.connect()
con.execute("CREATE TABLE users AS SELECT * FROM (VALUES (1, 'ana'), (2, 'rui')) t(id, name)")
user_input = "x' OR '1'='1"
unsafe = con.execute(f"SELECT COUNT(*) FROM users WHERE name = '{user_input}'").fetchone()[0]
safe = con.execute("SELECT COUNT(*) FROM users WHERE name = ?", [user_input]).fetchone()[0]
print(unsafe, safe)

# Output: 2 0. String formatting returns every row, a bound parameter returns none.
