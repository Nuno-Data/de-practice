# Pipeline Performance and Parallelism: Python: incremental load with a watermark

rows = [{"id": 1, "updated": "2026-12-01"}, {"id": 2, "updated": "2026-12-03"}, {"id": 3, "updated": "2026-12-04"}]
watermark = "2026-12-02"
new = [r for r in rows if r["updated"] > watermark]
print([r["id"] for r in new], max(r["updated"] for r in new))

# Output: [2, 3] 2026-12-04. Only changed rows are loaded, and the new watermark is saved after a successful load.
