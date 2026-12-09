# Artifacts, Versioning and Releases: Python: next semantic version

def bump(version, change):
    major, minor, patch = map(int, version.split("."))
    return {"breaking": f"{major + 1}.0.0", "feature": f"{major}.{minor + 1}.0", "fix": f"{major}.{minor}.{patch + 1}"}[change]

print(bump("1.4.2", "fix"), bump("1.4.2", "feature"), bump("1.4.2", "breaking"))

# Output: 1.4.3 1.5.0 2.0.0
