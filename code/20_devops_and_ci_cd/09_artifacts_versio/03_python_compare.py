# Artifacts, Versioning and Releases: Python: compare versions correctly

from packaging.version import Version

versions = ["1.10.0", "1.9.3", "1.10.0rc1"]
print(sorted(versions), sorted(versions, key=Version))

# Output: text sort gives ['1.10.0', '1.10.0rc1', '1.9.3'], version sort gives ['1.9.3', '1.10.0rc1', '1.10.0']
