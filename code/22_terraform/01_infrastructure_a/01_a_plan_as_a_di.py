# Infrastructure as Code Basics: A plan as a difference of maps

code = {"bucket.raw": {"versioning": True, "location": "EU"}, "bucket.curated": {"versioning": True, "location": "EU"}}
real = {"bucket.raw": {"versioning": False, "location": "EU"}, "bucket.old": {"versioning": False, "location": "US"}}
plan = {}
for addr in code.keys() | real.keys():
    if addr not in real:
        plan[addr] = "create"
    elif addr not in code:
        plan[addr] = "delete"
    elif code[addr] != real[addr]:
        plan[addr] = "update"
print(dict(sorted(plan.items())))

# Output: {'bucket.curated': 'create', 'bucket.old': 'delete', 'bucket.raw': 'update'}
