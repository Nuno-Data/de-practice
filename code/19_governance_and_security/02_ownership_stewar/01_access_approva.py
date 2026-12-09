# Ownership, Stewardship and Roles: Access approvals routed to owners

owners = {"hr": "head-of-hr", "sales": "sales-ops"}
requests = [{"user": "ana", "dataset": "hr.salaries", "purpose": "audit"}, {"user": "rui", "dataset": "web.clicks", "purpose": "analysis"}]
for r in requests:
    print(r["dataset"], "->", owners.get(r["dataset"].split(".")[0], "no owner: escalate"))

# Output: hr.salaries -> head-of-hr, web.clicks -> no owner: escalate
