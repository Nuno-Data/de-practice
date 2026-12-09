# IAM and Service Accounts: Two permissions for one query

job_user = {("ana", "analytics-dev")}
data_viewer = {("ana", "sales-prod.orders_ds")}

def can_query(person, run_project, dataset):
    return (person, run_project) in job_user and (person, dataset) in data_viewer

print(can_query("ana", "analytics-dev", "sales-prod.orders_ds"), can_query("ana", "sales-prod", "sales-prod.orders_ds"))

# Output: True False. Ana can read the data, but cannot run jobs paid by sales-prod.
