# Azure Functions and Logic Apps: Connections under scale out

instances, per_instance, db_limit = 60, 8, 200
print(instances * per_instance, db_limit // per_instance)

# Output: 480 25. The database allows 200, so at most 25 instances.
