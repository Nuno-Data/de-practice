# Athena and Lake Formation: Python: estimate scan reduction

csv_gb, parquet_gb, columns_read, total_columns = 100, 25, 3, 10
print(csv_gb, parquet_gb * columns_read / total_columns)

# Output: 100 7.5 GB in an illustrative equal-column case
