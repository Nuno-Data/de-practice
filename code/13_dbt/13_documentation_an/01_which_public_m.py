# Documentation and Exposures: Which public models are incomplete?

models = {
    "fct_orders": {"description": "One row per paid order", "owner": "sales", "key_test": True},
    "dim_customer": {"description": "", "owner": "crm", "key_test": True},
    "fct_refunds": {"description": "One row per refund", "owner": None, "key_test": False},
}
print({m: [k for k, v in f.items() if not v] for m, f in models.items() if not all(f.values())})

# Output: {'dim_customer': ['description'], 'fct_refunds': ['owner', 'key_test']}
