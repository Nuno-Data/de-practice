# IAM and Service Accounts: Python: least-privilege check (simulation)

needed = {"bigquery.jobs.create", "bigquery.tables.getData"}
granted = needed | {"bigquery.tables.delete"}
print(sorted(granted - needed), needed <= granted)

# Output: ['bigquery.tables.delete'] True
