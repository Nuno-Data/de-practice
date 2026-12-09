# Data Governance Basics: Python: governance checklist for a data product

product = {"owner": "sales-team", "description": "Daily sales by store", "classification": None, "retention_days": 730, "tests": 6}
required = ["owner", "description", "classification", "retention_days", "tests"]
print([k for k in required if not product.get(k)])

# Output: ['classification']
