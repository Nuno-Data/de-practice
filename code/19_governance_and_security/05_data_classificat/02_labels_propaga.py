# Data Classification: Labels propagate downstream unless removed

labels = {"crm.email": "confidential", "crm.city": "internal"}
derived = {"mart.contacts": ["crm.email", "crm.city"], "mart.city_counts": ["crm.city"]}
rank = {"public": 0, "internal": 1, "confidential": 2, "restricted": 3}
print({t: max((labels[c] for c in cols), key=rank.get) for t, cols in derived.items()})

# Output: {'mart.contacts': 'confidential', 'mart.city_counts': 'internal'}
