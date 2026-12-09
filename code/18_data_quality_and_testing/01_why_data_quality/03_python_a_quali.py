# Why Data Quality Matters: Python: a quality gate

checks = {"no_null_ids": True, "row_count_ok": True, "fresh": False}
print("publish" if all(checks.values()) else "block: " + ", ".join(k for k, ok in checks.items() if not ok))

# Output: block: fresh
