# Providers and Resources: prevent_destroy as a plan guard

protected = {"google_bigquery_dataset.marts", "google_storage_bucket.raw"}
plan = [("google_bigquery_dataset.marts", "replace"), ("google_storage_bucket.tmp", "delete")]
errors = [a for a, act in plan if act in ("delete", "replace") and a in protected]
print(f"Error: Instance cannot be destroyed: {errors[0]}" if errors else "plan ok")

# Output: Error: Instance cannot be destroyed: google_bigquery_dataset.marts. The whole plan fails, so nothing is applied.
