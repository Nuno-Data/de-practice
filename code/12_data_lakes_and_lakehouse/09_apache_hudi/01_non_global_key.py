# Apache Hudi: Non-global keys create two rows

table = {}
for country, key, city, seq in [("PT", 1, "Porto", 1), ("ES", 1, "Madrid", 2)]:
    table[(country, key)] = (city, seq)
global_table = {}
for country, key, city, seq in [("PT", 1, "Porto", 1), ("ES", 1, "Madrid", 2)]:
    if seq > global_table.get(key, (None, 0))[1]:
        global_table[key] = (city, seq)
print(len(table), len(global_table), global_table[1][0])

# Output: 2 1 Madrid
