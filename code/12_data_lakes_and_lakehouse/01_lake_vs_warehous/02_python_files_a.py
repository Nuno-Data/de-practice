# Lake vs Warehouse vs Lakehouse: Python: files alone can show a partial write

published = ["part-1", "part-2"]
new_files = ["part-1", "part-2", "part-3"]
print(len(published), len(published + new_files[2:]))

# Output: 2 3. Without a table commit, readers may see a set that is still changing.
