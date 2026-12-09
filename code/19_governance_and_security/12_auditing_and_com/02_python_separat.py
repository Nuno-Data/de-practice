# Auditing and Compliance: Python: separation of duties

changes = [{"id": 1, "author": "ana", "approver": "rui"}, {"id": 2, "author": "eva", "approver": "eva"}]
print([c["id"] for c in changes if c["author"] == c["approver"]])

# Output: [2]
