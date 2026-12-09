# Retention and Deletion: Python: legal hold wins over retention

def action(age_days, keep_days, legal_hold):
    if legal_hold:
        return "keep (hold)"
    return "delete" if age_days > keep_days else "keep"

print(action(800, 730, False), action(800, 730, True), action(100, 730, False))

# Output: delete keep (hold) keep
