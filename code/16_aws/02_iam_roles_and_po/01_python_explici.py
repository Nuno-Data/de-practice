# IAM Roles and Policies: Python: explicit deny (simulation)

def decision(statements, action):
    effects = [effect for effect, actions in statements if action in actions]
    return "deny" if "Deny" in effects or "Allow" not in effects else "allow"

policy = [("Allow", {"s3:GetObject", "s3:PutObject"}), ("Deny", {"s3:PutObject"})]
print(decision(policy, "s3:GetObject"), decision(policy, "s3:PutObject"), decision(policy, "s3:DeleteObject"))

# Output: allow deny deny. Real evaluation includes more policy types.
