# Design: Multi-Tenant Data Platform: Python: cost per tenant from query tags

queries = [("acme", 120), ("globex", 30), ("acme", 50), ("initech", 300)]
from collections import defaultdict
cost = defaultdict(int)
for tenant, gb in queries:
    cost[tenant] += gb
print(max(cost, key=cost.get), dict(cost))

# Output: initech {'acme': 170, 'globex': 30, 'initech': 300}. One tenant scans the most: candidate for its own reservation or pricing tier.
