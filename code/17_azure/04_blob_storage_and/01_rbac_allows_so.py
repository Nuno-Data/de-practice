# Blob Storage and ADLS Gen2: RBAC allows, so the ACL is not asked

def can_read(role_allows, acl_allows):
    return True if role_allows else acl_allows

print(can_read(True, False), can_read(False, True), can_read(False, False))

# Output: True True False. The first case surprises teams that rely on ACLs.
