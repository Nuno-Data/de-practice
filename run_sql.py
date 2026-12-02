"""Run a SQL example file in an empty SQLite database and print every result."""
import sqlite3, sys
from pathlib import Path


def run(path):
    db = sqlite3.connect(":memory:", isolation_level=None)
    statement = ""
    try:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.startswith("--"):
                print(line)
                continue
            statement += line + "\n"
            if sqlite3.complete_statement(statement):
                cursor = db.execute(statement)
                if cursor.description:
                    print("   ", [c[0] for c in cursor.description])
                    for row in cursor:
                        print("   ", row)
                statement = ""
        if statement.strip():
            raise ValueError(f"incomplete statement in {path}")
    finally:
        db.close()


if __name__ == "__main__":
    for name in sys.argv[1:]:
        run(name)
