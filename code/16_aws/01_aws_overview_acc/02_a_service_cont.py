# AWS Overview: Accounts, Regions, Billing: A service control policy limits and never grants

def allowed(action, scp, iam):
    return action in scp and action in iam

scp = {"s3:GetObject", "s3:PutObject"}
print(allowed("s3:GetObject", scp, {"s3:GetObject"}), allowed("ec2:RunInstances", scp, {"ec2:RunInstances"}), allowed("s3:PutObject", scp, set()))

# Output: True False False
