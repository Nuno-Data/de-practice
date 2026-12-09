# Workspaces and Environments: Python: settings from the workspace name

sizes = {"dev": {"slots": 100, "nodes": 1}, "prod": {"slots": 2000, "nodes": 5}}
workspace = "feature-123"
print(sizes.get(workspace, sizes["dev"]))

# Output: {'slots': 100, 'nodes': 1}. Feature workspaces fall back to dev sizing.
