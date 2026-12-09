# Variables, Locals and Outputs: Python: optional attributes with defaults

datasets = {"raw": {}, "marts": {"location": "US", "ttl_days": 30}}
resolved = {k: {"location": v.get("location", "EU"), "ttl_days": v.get("ttl_days")} for k, v in datasets.items()}
print(resolved)

# Output: {'raw': {'location': 'EU', 'ttl_days': None}, 'marts': {'location': 'US', 'ttl_days': 30}}
