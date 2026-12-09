# Azure Overview: Subscriptions, Resource Groups, Billing: Roles add up and cannot be reduced below

assignments = [("/mg", "ana", "Contributor"), ("/mg/sub/rg", "ana", "Reader")]

def roles(user, scope):
    return {r for s, u, r in assignments if u == user and (scope == s or scope.startswith(s + "/"))}

print(sorted(roles("ana", "/mg/sub/rg")))

# Output: ['Contributor', 'Reader']. The lower Reader does not remove Contributor.
