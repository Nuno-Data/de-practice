# Row vs Columnar Storage: Python: the same data in two layouts

rows = [(1, "Porto", 50), (2, "Porto", 30), (3, "Lisbon", 20)]
columns = {
    "id": [1, 2, 3],
    "city": ["Porto", "Porto", "Lisbon"],
    "total": [50, 30, 20],
}
print(sum(row[2] for row in rows), sum(columns["total"]))

# Output: 100 100. Only the columnar version can leave other columns unread on disk.
