# Zones and Medallion Architecture: Python: gate publication

checks = {"unique_id": True, "valid_total": True, "fresh": False}
print("publish" if all(checks.values()) else "hold", [name for name, passed in checks.items() if not passed])

# Output: hold ['fresh']
