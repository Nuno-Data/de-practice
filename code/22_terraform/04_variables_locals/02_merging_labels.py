# Variables, Locals and Outputs: Merging labels with per-item overrides

common = {"team": "data", "env": "prod", "managed_by": "terraform"}
datasets = {"raw": {"labels": {}}, "finance": {"labels": {"team": "finance", "pii": "true"}}}
final = {k: {**common, **v["labels"]} for k, v in datasets.items()}
print(final["finance"])

# Output: {'team': 'finance', 'env': 'prod', 'managed_by': 'terraform', 'pii': 'true'}. Like merge(local.common, each.value.labels): later maps win.
