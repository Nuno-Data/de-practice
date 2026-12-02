# IAM and Service Accounts: Python: inherited access (simulation)

grants = {"organization": {"auditor"}, "project": {"engineer"}, "dataset": {"analyst"}}
effective = set().union(*grants.values())
print(sorted(effective))

# Output: ['analyst', 'auditor', 'engineer']. Real policies also include denies and conditions.
