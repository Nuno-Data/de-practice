# Data Sources, Loops and Conditionals: try and coalesce

datasets = {"raw": {}, "marts": {"retention": {"days": 90}}}

def retention(d, default=30):
    try:
        return d["retention"]["days"]
    except KeyError:
        return default

print({k: retention(v) for k, v in datasets.items()})

# Output: {'raw': 30, 'marts': 90}. Like try(each.value.retention.days, 30) in HCL.
