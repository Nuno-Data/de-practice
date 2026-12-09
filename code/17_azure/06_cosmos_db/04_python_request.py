# Cosmos DB: Python: request units

reads_per_second, writes_per_second = 500, 100
read_ru, write_ru = 1, 6
print(reads_per_second * read_ru + writes_per_second * write_ru)

# Output: 1100 RU/s, with illustrative costs per 1 KB item
