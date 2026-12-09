# Infrastructure as Code Basics: Force-new arguments decide update or replace

force_new = {"google_storage_bucket": {"name", "location"}, "google_bigquery_dataset": {"dataset_id", "location"}}

def action(rtype, changed):
    return "replace" if changed & force_new[rtype] else "update in place"

print(action("google_storage_bucket", {"labels"}), "|", action("google_bigquery_dataset", {"location"}))

# Output: update in place | replace. Changing a dataset location means destroying it and its tables.
