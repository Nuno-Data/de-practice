# Data Governance Basics: A policy a machine can check

models = [{"name": "fct_sales", "description": "Daily sales", "owner": "sales"}, {"name": "int_tmp", "description": "", "owner": None}]
errors = [f"{m['name']}: missing {k}" for m in models for k in ("description", "owner") if not m[k]]
print(errors or "CI passes")

# Output: ['int_tmp: missing description', 'int_tmp: missing owner']. A CI check enforces the rule on every change.
