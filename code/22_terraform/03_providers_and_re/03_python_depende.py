# Providers and Resources: Python: dependency graph decides the order

from graphlib import TopologicalSorter

deps = {"bucket_versioning": {"bucket"}, "bucket": set(), "iam_policy": {"bucket"}, "role_attachment": {"iam_policy", "role"}, "role": set()}
ts = TopologicalSorter(deps)
ts.prepare()
waves = []
while ts.is_active():
    ready = sorted(ts.get_ready())
    waves.append(ready)
    ts.done(*ready)
print(waves)

# Output: [['bucket', 'role'], ['bucket_versioning', 'iam_policy'], ['role_attachment']]. Each wave runs in parallel.
