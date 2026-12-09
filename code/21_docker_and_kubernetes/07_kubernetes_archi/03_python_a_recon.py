# Kubernetes Architecture: Python: a reconciliation loop

desired = 3
actual = ["pod-a", "pod-b"]
for step in range(3):
    if len(actual) < desired:
        actual.append(f"pod-new{step}")
    elif len(actual) > desired:
        actual.pop()
print(len(actual), actual[-1])

# Output: 3 pod-new0. The controller compares desired and actual state and acts until they match.
