# Modules: Python: a module as a function

def lake_bucket(name, location="EU", versioning=True, labels=None):
    return {"name": name, "location": location, "versioning": versioning, "uniform_access": True, "labels": {"managed_by": "terraform", **(labels or {})}}

raw = lake_bucket("acme-lake-raw-prod", labels={"zone": "raw"})
print(raw["uniform_access"], raw["labels"])

# Output: True {'managed_by': 'terraform', 'zone': 'raw'}. Secure defaults come for free, callers set only what differs.
