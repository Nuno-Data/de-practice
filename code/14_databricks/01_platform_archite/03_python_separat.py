# Platform Architecture: Python: separate the responsibilities

services = {
    "control": ["workspace", "job scheduling"],
    "compute": ["spark", "sql warehouse"],
    "storage": ["delta files"],
    "governance": ["unity catalog"],
}
print(next(name for name, parts in services.items() if "spark" in parts))

# Output: compute
