# What a Data Warehouse Is: Columns decide what is read

lines = 200_000 * 3 * 365
stored_gb = lines * 20 / 1e9
three_of_twenty_gb = stored_gb * 3 / 20
print(lines, round(stored_gb, 2), round(three_of_twenty_gb, 2))

# Output: 219000000 4.38 0.66. Lines per year, stored GB, and GB read for three equal-sized columns.
