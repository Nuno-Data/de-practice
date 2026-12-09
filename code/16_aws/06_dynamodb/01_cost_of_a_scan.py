# DynamoDB: Cost of a scan

gb = 500
units = gb * 1024 * 1024 / 8
print(round(units / 1e6, 1), "million eventually consistent read units")

# Output: 65.5 million eventually consistent read units, counting 500 GiB
