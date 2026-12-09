# Data Catalogs and Metadata: Rank search results by trust

results = [("customers_v2_tmp", 3, False), ("dim_customer", 120, True), ("customers_old", 40, False)]
print([name for name, queries, certified in sorted(results, key=lambda r: (not r[2], -r[1]))])

# Output: ['dim_customer', 'customers_old', 'customers_v2_tmp']. Certified and popular first.
