# Data Architecture Patterns: Lambda, Kappa, Data Mesh: Python: rebuild Kappa state by replay

events = [("deposit", 100), ("withdraw", 30), ("deposit", 10)]

def replay(events):
    balance = 0
    for kind, amount in events:
        balance += amount if kind == "deposit" else -amount
    return balance

print(replay(events))

# Output: 80
