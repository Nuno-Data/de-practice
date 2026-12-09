# Cloud Cost Basics and FinOps: Forecasting with growth

monthly = 20_000
growth = 0.05
year = [round(monthly * (1 + growth) ** m) for m in range(12)]
print(year[-1], sum(year))

# Output: 34207 318344. Five percent growth a month means the December bill is 71 percent higher than January's; a flat budget of 240,000 would be exceeded by about a third.
