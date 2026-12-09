# Choosing a Database: Requests per month

per_month = 1000 * 86_400 * 30
price_per_million = 1.0
print(per_month, round(per_month / 1e6 * price_per_million))

# Output: 2592000000 2592. At an illustrative 1 dollar per million requests, 1,000 per second cost 2,592 dollars per month.
