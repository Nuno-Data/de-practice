# Lake vs Warehouse vs Lakehouse: Monthly cost with and without a copy

tb, price = 100, 23
one_copy = tb * price
two_copies = one_copy + tb * price + 1500  # pipeline and checks, illustrative
print(one_copy, two_copies, two_copies - one_copy)

# Output: 2300 6100 3800
