# Open Table Formats Overview: Write amplification

file_mb, changed_rows, change_kb_per_row = 256, 10, 1
copy_on_write = file_mb * 1024
merge_on_read = changed_rows * change_kb_per_row
print(copy_on_write, merge_on_read, copy_on_write / changed_rows / 1024)

# Output: 262144 10 25.6. KB written by each method, and MB per changed row for copy on write.
