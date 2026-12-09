# Data Sources, Loops and Conditionals: Python: setproduct for environment and region pairs

from itertools import product

pairs = {f"{e}-{r}": {"env": e, "region": r} for e, r in product(["dev", "prod"], ["eu", "us"])}
print(sorted(pairs))

# Output: ['dev-eu', 'dev-us', 'prod-eu', 'prod-us']. A map with stable keys, ready for for_each.
