# Comprehensions, Iterators and Generators: Group consecutive rows

from itertools import groupby

rows = [("Porto", 10), ("Lisbon", 20), ("Porto", 30)]
rows.sort(key=lambda row: row[0])
for city, group in groupby(rows, key=lambda row: row[0]):
    print(city, sum(amount for _, amount in group))

# Output: Lisbon 20, then Porto 40
