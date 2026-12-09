# Networking for Data Engineers: Where does the path break?

checks = [("dns", True), ("route", True), ("sg outbound", True), ("sg inbound from source group", False), ("listener", True), ("tls/auth", True)]
print(next(name for name, ok in checks if not ok))

# Output: sg inbound from source group
