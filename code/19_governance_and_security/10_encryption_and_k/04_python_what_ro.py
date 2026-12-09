# Encryption and Key Management: Python: what rotation means

versions = {1: "key-v1", 2: "key-v2"}
files = [("2025.parquet", 1), ("2026.parquet", 2)]
primary = max(versions)
print([(name, versions[v]) for name, v in files], "new writes use", versions[primary])

# Output: both files stay readable with their own version, and new writes use key-v2
