# Continuous Delivery and Deployment: Python: promote one artifact

artifact = "pipeline-1.4.0.whl"
stages = ["dev", "staging", "prod"]
results = {"dev": True, "staging": True}
deployed = []
for s in stages:
    deployed.append((s, artifact))
    if not results.get(s, True):
        break
print(deployed)

# Output: the same file pipeline-1.4.0.whl goes to dev, staging and prod
