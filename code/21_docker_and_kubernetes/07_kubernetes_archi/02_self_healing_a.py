# Kubernetes Architecture: Self-healing after deleting a pod

desired = 3
pods = {"etl-a", "etl-b", "etl-c"}
pods.discard("etl-b")
created = []
while len(pods) < desired:
    name = f"etl-{len(created) + 4}"
    pods.add(name)
    created.append(name)
print(len(pods), created)

# Output: 3 ['etl-4']. Deleting a pod does not reduce replicas: the controller replaces it.
