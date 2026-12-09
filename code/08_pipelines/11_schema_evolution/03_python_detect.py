# Schema Evolution: Python: detect drift

expected = {"id": "int", "city": "str"}
actual = {"id": "str", "city": "str", "new": "str"}
print({
    "missing": sorted(expected.keys() - actual.keys()),
    "extra": sorted(actual.keys() - expected.keys()),
    "changed": sorted(k for k in expected.keys() & actual.keys() if expected[k] != actual[k]),
})

# Output: {'missing': [], 'extra': ['new'], 'changed': ['id']}
