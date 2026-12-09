# Pods, Deployments and Services: Rolling update step by step

replicas, max_surge, max_unavailable = 4, 1, 0
old, new, steps = replicas, 0, 0
while new < replicas:
    new += 1
    old -= 1
    steps += 1
    assert old + new <= replicas + max_surge and old + new >= replicas - max_unavailable
print(steps, old, new)

# Output: 4 0 4. With surge 1 and unavailable 0, one new pod is added and one old removed per step, so capacity never drops.
