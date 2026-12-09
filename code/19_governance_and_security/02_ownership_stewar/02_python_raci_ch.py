# Ownership, Stewardship and Roles: Python: RACI check

raci = {"approve access": {"owner": "A", "steward": "C", "custodian": "R"}, "define metric": {"owner": "A", "steward": "R"}, "restore backup": {"custodian": "R"}}
print([task for task, roles in raci.items() if list(roles.values()).count("A") != 1])

# Output: ['restore backup']. Every task needs exactly one accountable role.
