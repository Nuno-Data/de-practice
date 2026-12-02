"""Run a .duck.sql example file in an empty DuckDB database and print every result."""
import sys
from pathlib import Path

import duckdb


def run(path):
    with duckdb.connect() as db:
        for statement in duckdb.extract_statements(Path(path).read_text(encoding="utf-8")):
            text = statement.query.strip()
            result = db.execute(statement)
            lines = [l for l in text.splitlines() if not l.startswith("--")]
            if lines and lines[0].upper().startswith(("SELECT", "WITH", "EXPLAIN")):
                for line in lines:
                    print(line)
                for row in result.fetchall():
                    print("   ", *row)


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
