# Monitoring, Alerting and SLAs: Predict a missed deadline

def status(now, deadline, typical, worst, started, progress):
    remaining = worst if not started else typical * (1 - progress)
    return "page" if now + remaining > deadline else "ok"

print(status(360, 480, 90, 130, False, 0), status(300, 480, 90, 130, False, 0), status(450, 480, 90, 130, True, 0.5))

# Output: page ok page. Minutes after midnight: not started at 6:00 is already risky, at 5:00 it is fine, and half done at 7:30 will be late.
