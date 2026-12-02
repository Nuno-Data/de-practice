# Partitioning and Sharding: Python: modulo sharding moves many keys

moved = sum(key % 4 != key % 5 for key in range(1000))
print(moved)

# Output: 800
