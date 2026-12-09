# Helm: Python: values precedence (deep merge)

def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out

defaults = {"replicas": 1, "resources": {"cpu": "500m", "memory": "1Gi"}}
prod = {"replicas": 3, "resources": {"memory": "4Gi"}}
cli = {"replicas": 4}
print(merge(merge(defaults, prod), cli))

# Output: {'replicas': 4, 'resources': {'cpu': '500m', 'memory': '4Gi'}}
