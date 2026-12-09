# GCP Overview: Projects, Regions, Billing: Python: find cross-region movement

resources = {"bucket": "EU", "job": "us-central1", "dataset": "EU"}
print(resources["bucket"] == resources["dataset"], resources["job"] == resources["dataset"])

# Output: True False. Real multi-region and region compatibility needs service-specific rules.
