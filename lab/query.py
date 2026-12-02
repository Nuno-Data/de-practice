"""Run SQL against lab.duckdb: python query.py "SELECT ..." or python query.py file.sql"""
import sys
from pathlib import Path

import duckdb

DATABASE = Path(__file__).with_name("lab.duckdb")

if __name__ == "__main__":
    if not DATABASE.exists():
        raise SystemExit("Run build_lab.py first")
    text = " ".join(sys.argv[1:])
    if text.endswith(".sql"):
        text = Path(text).read_text(encoding="utf-8")
    with duckdb.connect(str(DATABASE)) as db:
        for statement in duckdb.extract_statements(text):
            db.execute(statement)
            print(*[c[0] for c in db.description], sep=" | ")
            for row in db.fetchmany(50):
                print(*row, sep=" | ")
