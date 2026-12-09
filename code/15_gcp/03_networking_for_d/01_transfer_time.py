# Networking for Data Engineers: Transfer time

def days(tb, gbit_s, efficiency=0.7):
    return round(tb * 8e12 / (gbit_s * 1e9 * efficiency) / 86_400, 1)

print(days(50, 1), days(50, 10))

# Output: 6.6 0.7
