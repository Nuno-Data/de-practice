# Athena and Lake Formation: Layout gains multiply

csv = 5.0
gzip = csv * 0.25
parquet = csv * (4 / 40) * 0.2
parquet_day = parquet / 365
print(csv, gzip, round(parquet, 2), round(parquet_day, 5))

# Output: 5.0 1.25 0.1 0.00027. Illustrative cost per query, before the 10 MB minimum.
