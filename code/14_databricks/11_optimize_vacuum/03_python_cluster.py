# OPTIMIZE, VACUUM and Liquid Clustering: Python: clustering and file skipping

files = [(1, 100), (101, 200), (201, 300), (301, 400)]
print(sum(high >= 150 and low <= 180 for low, high in files), len(files))

# Output: 1 4
