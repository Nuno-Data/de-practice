# Continuous Delivery and Deployment: Automatic rollback on failed verification

def deploy(new, current, smoke_ok):
    active = new
    if not smoke_ok(new):
        active = current
    return active

print(deploy("1.5.0", "1.4.3", lambda v: v != "1.5.0"), deploy("1.5.1", "1.4.3", lambda v: True))

# Output: 1.4.3 1.5.1. The failed version is replaced at once by the last good one.
