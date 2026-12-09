# Row vs Columnar Storage: Bytes read

rows, columns, width = 100_000_000, 50, 8
row_store = rows * columns * width / 1e9
column_store = rows * 1 * width / 1e9
print(row_store, column_store, round(row_store / column_store))

# Output: 40.0 0.8 50
