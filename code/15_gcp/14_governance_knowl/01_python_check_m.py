# Governance: Knowledge Catalog (formerly Dataplex): Python: check metadata completeness

required = {"owner", "description", "classification", "freshness"}
entry = {"owner": "sales", "description": "Orders", "classification": "internal"}
print(sorted(required - entry.keys()))

# Output: ['freshness']
