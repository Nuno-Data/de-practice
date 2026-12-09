# Azure Overview: Subscriptions, Resource Groups, Billing: Python: inherited role assignments (simulation)

scope = "/mg-data/sub-prod/rg-lake/stlake"
grants = {"/mg-data": {"Reader"}, "/mg-data/sub-prod/rg-lake": {"Contributor"}, "/mg-data/sub-dev": {"Owner"}}
effective = set()
for level, roles in grants.items():
    if scope == level or scope.startswith(level + "/"):
        effective |= roles
print(sorted(effective))

# Output: ['Contributor', 'Reader']
