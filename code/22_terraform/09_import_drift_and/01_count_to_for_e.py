# Import, Drift and Refactoring: count to for_each needs moved blocks

old = ["raw", "curated", "marts"]
moved = [f'moved {{ from = aws_s3_bucket.this[{i}] to = aws_s3_bucket.this["{name}"] }}' for i, name in enumerate(old)]
print(moved[0])
print(len(moved), "moves, 0 destroys")

# Output: moved { from = aws_s3_bucket.this[0] to = aws_s3_bucket.this["raw"] }, then 3 moves, 0 destroys.
