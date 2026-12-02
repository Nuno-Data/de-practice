# File and Object Storage Ingestion: Python: wait for every expected file

manifest = {"files": ["part-1.csv", "part-2.csv"]}
arrived = {"part-1.csv"}
missing = sorted(set(manifest["files"]) - arrived)
print(missing, not missing)

# Output: ['part-2.csv'] False
