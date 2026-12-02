# Cloud Storage: Python: early-deletion check

minimum = {"STANDARD": 0, "NEARLINE": 30, "COLDLINE": 90, "ARCHIVE": 365}
print(max(0, minimum["COLDLINE"] - 60))

# Output: 30 remaining minimum days
