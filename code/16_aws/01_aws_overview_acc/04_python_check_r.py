# AWS Overview: Accounts, Regions, Billing: Python: check Region alignment

regions = {"bucket": "eu-west-1", "job": "eu-west-1", "warehouse": "us-east-1"}
print([name for name, region in regions.items() if region != regions["bucket"]])

# Output: ['warehouse']
