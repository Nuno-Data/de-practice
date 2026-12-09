# Kubernetes Architecture: Python: label selector

pods = [{"name": "etl-1", "labels": {"app": "etl", "env": "prod"}}, {"name": "etl-2", "labels": {"app": "etl", "env": "dev"}}, {"name": "api-1", "labels": {"app": "api", "env": "prod"}}]
selector = {"app": "etl", "env": "prod"}
print([p["name"] for p in pods if selector.items() <= p["labels"].items()])

# Output: ['etl-1']
