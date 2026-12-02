# GCP Overview: Projects, Regions, Billing: Python: validate resource labels

required = {"environment", "owner", "cost_center"}
labels = {"environment": "dev", "owner": "data"}
print(sorted(required - labels.keys()))

# Output: ['cost_center']
