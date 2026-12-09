# Import, Drift and Refactoring: Python: rename without a moved block

state = {"google_bigquery_dataset.analytics": "projects/p/datasets/analytics"}
code = {"module.warehouse.google_bigquery_dataset.analytics"}
plan = [("destroy", a) for a in state if a not in code] + [("create", a) for a in code if a not in state]
print(plan)

# Output: a destroy of the old address and a create of the new one. Without a moved block a simple rename would delete and recreate the dataset with all its tables.
