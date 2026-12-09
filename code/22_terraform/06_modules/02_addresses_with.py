# Modules: Addresses with for_each on a module

zones = ["raw", "curated", "marts"]
print([f'module.zone["{z}"].google_storage_bucket.this' for z in zones][:2])

# Output: ['module.zone["raw"].google_storage_bucket.this', 'module.zone["curated"].google_storage_bucket.this']. Stable keys keep addresses stable when zones are added or removed.
