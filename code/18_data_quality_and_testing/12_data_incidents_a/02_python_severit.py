# Data Incidents and Root Cause Analysis: Python: severity from impact

def severity(users, financial, regulatory):
    if regulatory or financial:
        return "SEV1"
    return "SEV2" if users > 50 else "SEV3"

print(severity(200, False, False), severity(3, True, False), severity(10, False, False))

# Output: SEV2 SEV1 SEV3
