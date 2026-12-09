# Blob Storage and ADLS Gen2: Python: ACL needs execute on parents

acl = {"/": "--x", "/raw": "--x", "/raw/orders": "r-x"}

def can_list(path):
    parents = ["/"] + ["/" + "/".join(path.strip("/").split("/")[:i]) for i in range(1, path.count("/"))]
    return all("x" in acl.get(p, "") for p in parents) and "r" in acl.get(path, "")

print(can_list("/raw/orders"), can_list("/raw"))

# Output: True False
