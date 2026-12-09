# Asset Bundles and CI-CD: Python: validate target policy

targets = {"dev": {"mode": "development", "owner": "me"}, "prod": {"mode": "production", "owner": "service-principal"}}

def errors(name, target):
    if name == "prod" and target["owner"] == "me":
        return ["personal owner"]
    return [] if target["mode"] else ["mode missing"]

print({name: errors(name, target) for name, target in targets.items()})

# Output: {'dev': [], 'prod': []}
