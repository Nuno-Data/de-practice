# IAM and Service Accounts: Python: find risky key age

keys = [{"account": "loader", "days": 12}, {"account": "old", "days": 180}]
print([key["account"] for key in keys if key["days"] > 90])

# Output: ['old']
