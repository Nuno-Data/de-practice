# Asset Bundles and CI-CD: What differs between targets?

dev = {"mode": "development", "schedule": "PAUSED", "run_as": "user", "max_workers": 2, "catalog": "dev"}
prod = {"mode": "production", "schedule": "UNPAUSED", "run_as": "sp-prod", "max_workers": 8, "catalog": "prod"}
rules = [("run_as", lambda v: v.startswith("sp-")), ("catalog", lambda v: v == "prod"), ("schedule", lambda v: v == "UNPAUSED")]
print([k for k, ok in rules if not ok(prod[k])], [k for k, ok in rules if not ok(dev[k])])

# Output: [] ['run_as', 'catalog', 'schedule']. Production passes its rules, and the development target would not.
