# IAM and Service Accounts: Hidden power through impersonation

roles = {"dev": {"viewer"}, "sa-deploy": {"project admin"}, "sa-report": {"viewer"}}
can_act_as = {"dev": ["sa-report", "sa-deploy"]}

def effective(p):
    found = set(roles.get(p, set()))
    for target in can_act_as.get(p, []):
        found |= effective(target)
    return found

print(sorted(roles["dev"]), sorted(effective("dev")))

# Output: ['viewer'] ['project admin', 'viewer']
