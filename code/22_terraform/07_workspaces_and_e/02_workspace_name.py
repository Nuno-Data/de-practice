# Workspaces and Environments: Workspace names must reach resource names

workspaces = ["default", "pr-412", "pr-415"]
names = [f"acme-lake-raw-{ws}" for ws in workspaces]
print(len(names) == len(set(names)), names[1])

# Output: True acme-lake-raw-pr-412. Including the workspace in globally unique names avoids collisions between parallel copies.
