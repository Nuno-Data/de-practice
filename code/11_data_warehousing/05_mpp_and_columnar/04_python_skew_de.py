# MPP and Columnar Execution: Python: skew decides elapsed time

rows_per_node, rows_per_second = [100, 100, 700], 100
print(max(rows_per_node) / rows_per_second, sum(rows_per_node) / len(rows_per_node) / rows_per_second)

# Output: 7.0 seconds with skew, compared with 3.0 if balanced
