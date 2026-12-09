# Artifacts, Versioning and Releases: Conventional Commits decide the bump

commits = ["fix: handle empty file", "feat: add store dimension", "docs: readme", "feat!: rename revenue to net_revenue"]
bump = "major" if any("!" in c.split(":")[0] for c in commits) else "minor" if any(c.startswith("feat") for c in commits) else "patch"
print(bump)

# Output: major
