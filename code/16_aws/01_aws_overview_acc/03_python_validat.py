# AWS Overview: Accounts, Regions, Billing: Python: validate tags

required = {"environment", "owner", "cost_center"}
tags = {"environment": "dev", "owner": "data"}
print(sorted(required - tags.keys()))

# Output: ['cost_center']
