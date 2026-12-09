# Providers and Resources: Python: version constraint ~> 6.0

from packaging.version import Version

def pessimistic(v, base="6.0"):
    b = Version(base)
    return b <= Version(v) < Version(f"{b.major + 1}.0")

print([v for v in ["5.99.0", "6.0.0", "6.12.1", "7.0.0"] if pessimistic(v)])

# Output: ['6.0.0', '6.12.1']
