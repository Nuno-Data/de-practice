# S3: KMS requests with and without bucket keys

reads = 10_000_000
price = 0.03 / 10_000
print(round(reads * price, 2), round(reads * 0.01 * price, 2))

# Output: 30.0 0.3. Illustrative request cost if bucket keys avoid 99 percent of the calls.
