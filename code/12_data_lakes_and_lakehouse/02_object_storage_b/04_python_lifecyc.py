# Object Storage Basics: Python: lifecycle decision

def action(age, legal_hold):
    if legal_hold:
        return "keep"
    return "delete" if age > 365 else "archive" if age > 90 else "standard"

print(action(30, False), action(120, False), action(500, False), action(500, True))

# Output: standard archive delete keep
