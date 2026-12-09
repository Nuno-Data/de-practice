# Monitoring, Security and Certification: Cheapest pattern that meets the goal

patterns = [("backup and restore", 480, 1), ("pilot light", 60, 3), ("warm standby", 10, 6), ("active-active", 1, 12)]

def choose(rto_minutes):
    return min((p for p in patterns if p[1] <= rto_minutes), key=lambda p: p[2])[0]

print(choose(600), choose(30), choose(5), sep=" | ")

# Output: backup and restore | warm standby | active-active. Recovery minutes and relative cost are illustrative.
