# Data Governance Basics: Python: policy as code

policy = {"confidential": {"requires_encryption": True, "public_share": False}}
dataset = {"classification": "confidential", "encrypted": True, "shared_publicly": True}
rule = policy[dataset["classification"]]
print(dataset["encrypted"] == rule["requires_encryption"], dataset["shared_publicly"] == rule["public_share"])

# Output: True False. Public sharing breaks the policy.
