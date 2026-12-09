# Registries and Image Security: Python: severity gate

findings = [("openssl", "CRITICAL", True), ("zlib", "HIGH", False), ("curl", "CRITICAL", False)]
blocking = [p for p, sev, fixable in findings if sev == "CRITICAL" and fixable]
print("fail" if blocking else "pass", blocking)

# Output: fail ['openssl']. Critical with an available fix blocks the build, others become tickets.
