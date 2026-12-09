# Access Control: RBAC and ABAC: Python: ABAC decision

def allowed(user, data, action):
    if data["classification"] == "restricted" and not user.get("clearance"):
        return False
    return action == "read" and user["department"] in data["departments"]

data = {"classification": "confidential", "departments": {"sales", "finance"}}
print(allowed({"department": "sales"}, data, "read"), allowed({"department": "hr"}, data, "read"))

# Output: True False
