# Helm: Lists are replaced, maps merged

def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

defaults = {"tolerations": [{"key": "spot"}, {"key": "batch"}], "labels": {"team": "data", "tier": "batch"}}
override = {"tolerations": [{"key": "gpu"}], "labels": {"tier": "critical"}}
print(merge(defaults, override))

# Output: {'tolerations': [{'key': 'gpu'}], 'labels': {'team': 'data', 'tier': 'critical'}}. The label map merged, but the list of tolerations was replaced entirely.
