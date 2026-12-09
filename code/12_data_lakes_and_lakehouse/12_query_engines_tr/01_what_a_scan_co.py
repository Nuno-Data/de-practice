# Query Engines: Trino, Athena, Spark: What a scan costs

price_per_tb = 5
csv_tb = 1.0
parquet_tb = csv_tb * (3 / 30) / 5
print(csv_tb * price_per_tb, round(parquet_tb * price_per_tb, 2))

# Output: 5.0 0.1
