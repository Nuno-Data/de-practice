# Terraform in CI and Best Practices: Gate on destructive changes in the JSON plan

plan = {"resource_changes": [
    {"address": "google_storage_bucket.raw", "change": {"actions": ["no-op"]}},
    {"address": "google_bigquery_table.orders", "change": {"actions": ["delete", "create"]}},
    {"address": "google_pubsub_topic.events", "change": {"actions": ["update"]}},
]}
destructive = [rc["address"] for rc in plan["resource_changes"] if "delete" in rc["change"]["actions"]]
print("needs extra approval:" if destructive else "ok", destructive)

# Output: needs extra approval: ['google_bigquery_table.orders']. A replace appears as delete plus create in the JSON plan.
