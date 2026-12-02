# Networking for Data Engineers: Python: troubleshoot in order

checks = [("dns", True), ("route", True), ("firewall", False), ("tls", None), ("iam", None)]
print(next(name for name, passed in checks if passed is False))

# Output: firewall
