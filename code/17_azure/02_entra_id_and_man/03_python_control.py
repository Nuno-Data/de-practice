# Entra ID and Managed Identities: Python: control and data plane (simulation)

roles = {
    "Owner": {"control:*"},
    "Storage Blob Data Reader": {"data:read"},
    "Storage Blob Data Contributor": {"data:read", "data:write"},
}

def can(assigned, action):
    return any(action in roles[r] for r in assigned)

print(can(["Owner"], "data:read"), can(["Owner", "Storage Blob Data Reader"], "data:read"))

# Output: False True
