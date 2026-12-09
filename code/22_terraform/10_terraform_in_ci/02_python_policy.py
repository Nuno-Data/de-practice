# Terraform in CI and Best Practices: Python: policy check on the JSON plan

plan = {"resource_changes": [
    {"address": "google_storage_bucket.raw", "type": "google_storage_bucket", "change": {"actions": ["create"], "after": {"labels": {"team": "data"}, "uniform_bucket_level_access": True}}},
    {"address": "google_storage_bucket.tmp", "type": "google_storage_bucket", "change": {"actions": ["create"], "after": {"labels": {}, "uniform_bucket_level_access": False}}},
]}
violations = []
for rc in plan["resource_changes"]:
    after = rc["change"]["after"] or {}
    if "team" not in after.get("labels", {}):
        violations.append(f"{rc['address']}: missing team label")
    if rc["type"] == "google_storage_bucket" and not after.get("uniform_bucket_level_access"):
        violations.append(f"{rc['address']}: uniform access disabled")
print(violations)

# Output: ['google_storage_bucket.tmp: missing team label', 'google_storage_bucket.tmp: uniform access disabled']
