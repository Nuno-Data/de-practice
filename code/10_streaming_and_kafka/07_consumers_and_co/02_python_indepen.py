# Consumers and Consumer Groups: Python: independent groups

log = ["a", "b", "c"]
offsets = {"analytics": 0, "fraud": 1}
print({group: log[offset:] for group, offset in offsets.items()})

# Output: analytics reads three events, and fraud reads two.
