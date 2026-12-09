# IAM Roles and Policies: Evaluate a request in order

def decide(action, denies, limits, identity, resource, cross_account=False):
    if action in denies:
        return "explicit deny"
    if not all(action in limit for limit in limits):
        return "outside a limit"
    ok = (action in identity and action in resource) if cross_account else (action in identity or action in resource)
    return "allow" if ok else "implicit deny"

r = {"s3:GetObject"}
print(decide("s3:GetObject", set(), [r], r, set()), decide("s3:GetObject", set(), [r], r, set(), True), decide("s3:GetObject", r, [r], r, r), sep=" | ")

# Output: allow | implicit deny | explicit deny. The same identity permission is not enough across accounts. Simplified model.
