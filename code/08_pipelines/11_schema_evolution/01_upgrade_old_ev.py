# Schema Evolution: Upgrade old events step by step

def v1_to_v2(e):
    return {"version": 2, "id": e["id"], "amount_cents": round(e["amount"] * 100)}

def v2_to_v3(e):
    return {**e, "version": 3, "currency": e.get("currency", "EUR")}

def upgrade(e):
    steps = {1: v1_to_v2, 2: v2_to_v3}
    while e["version"] in steps:
        e = steps[e["version"]](e)
    return e

print(upgrade({"version": 1, "id": 7, "amount": 12.5}))
print(upgrade({"version": 3, "id": 8, "amount_cents": 900, "currency": "USD"}))

# Output: both events end in version 3, with 1250 cents in EUR and 900 cents in USD.
