# Python Coding Questions: Strong answer: One pass with a dictionary; compare timestamps instead of trusting input order.

rows = [{"id": 1, "ts": "2026-12-01", "v": "a"}, {"id": 2, "ts": "2026-12-02", "v": "b"}, {"id": 1, "ts": "2026-12-03", "v": "c"}, {"id": 1, "ts": "2026-11-30", "v": "old"}]
latest = {}
for r in rows:
    if r["id"] not in latest or r["ts"] > latest[r["id"]]["ts"]:
        latest[r["id"]] = r
print(sorted((k, v["v"]) for k, v in latest.items()))

# Output: [(1, 'c'), (2, 'b')]. ISO date strings compare correctly as text; real timestamps should be parsed.
