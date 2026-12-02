# Object Storage Basics: Python: protect an overwrite with a version

objects = {"current.json": ("v1", "old")}

def put(key, value, expected):
    version = objects[key][0]
    if version != expected:
        return "precondition failed"
    objects[key] = ("v2", value)
    return "written"

print(put("current.json", "new", "v1"), put("current.json", "stale", "v1"))

# Output: written precondition failed
