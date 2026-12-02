# Catalogs and Metastores: Python: check catalog completeness

required = {"owner", "description", "classification", "freshness"}
entry = {"owner": "sales", "description": "One row per order", "classification": "internal"}
print(sorted(required - entry.keys()))

# Output: ['freshness']
