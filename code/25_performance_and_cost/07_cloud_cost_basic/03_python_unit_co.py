# Cloud Cost Basics and FinOps: Python: unit cost

monthly_usd = 18_000
pipelines = 120
tb_processed = 450
print(round(monthly_usd / pipelines), round(monthly_usd / tb_processed, 1))

# Output: 150 40.0. Cost per pipeline and per TB processed are easier to discuss than a total bill.
