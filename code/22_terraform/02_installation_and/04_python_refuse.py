# Installation and Core Workflow: Python: refuse risky plans automatically

plan = [{"address": "google_bigquery_dataset.analytics", "action": "replace"}, {"address": "google_storage_bucket.tmp", "action": "update"}]
protected = ("google_bigquery_dataset", "google_sql_database_instance", "aws_s3_bucket")
risky = [p["address"] for p in plan if p["action"] in ("delete", "replace") and p["address"].startswith(protected)]
print(risky or "ok")

# Output: ['google_bigquery_dataset.analytics']. Replacing a dataset deletes its tables, so CI should stop and ask for review.
