# Synapse Analytics: Cost per query, serverless

tb_csv, tb_parquet, price = 2.0, 0.3, 5
used_columns = 0.2
print(tb_csv * price, round(tb_parquet * used_columns * price, 2))

# Output: 10.0 0.3 with an illustrative price per TB: format and columns make the difference
