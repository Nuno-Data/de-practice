# Azure Data Factory: Python: metadata-driven loading

tables = [
    {"name": "orders", "mode": "incremental", "column": "updated_at", "watermark": "2026-11-30"},
    {"name": "countries", "mode": "full", "column": None, "watermark": None},
]
for t in tables:
    where = f" WHERE {t['column']} > '{t['watermark']}'" if t["mode"] == "incremental" else ""
    print(f"SELECT * FROM {t['name']}{where}")

# Output: SELECT * FROM orders WHERE updated_at > '2026-11-30', then SELECT * FROM countries. The values come from a trusted control table.
