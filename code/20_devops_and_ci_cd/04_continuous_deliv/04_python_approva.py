# Continuous Delivery and Deployment: Python: approval gate

def can_deploy(env, tests_passed, approvals, change_freeze):
    if not tests_passed or change_freeze:
        return False
    return approvals >= 1 if env == "prod" else True

print(can_deploy("staging", True, 0, False), can_deploy("prod", True, 0, False), can_deploy("prod", True, 1, True))

# Output: True False False
