# Bigtable and Firestore: Python: prefix scan

rows = {"d1#001": 20, "d1#002": 21, "d2#001": 30}
print([value for key, value in sorted(rows.items()) if key.startswith("d1#")])

# Output: [20, 21]
