# Azure Overview: Subscriptions, Resource Groups, Billing: Python: policy check before deployment (simulation)

allowed = {"westeurope", "northeurope"}
resources = {"stlake": "westeurope", "dbw": "northeurope", "evh": "eastus"}
print([name for name, region in resources.items() if region not in allowed])

# Output: ['evh']
