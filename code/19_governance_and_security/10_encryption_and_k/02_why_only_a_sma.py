# Encryption and Key Management: Why only a small key travels

data_gb, wrapped_key_bytes = 500, 184
print(data_gb * 1024 ** 3 // wrapped_key_bytes, "times smaller than sending the data")

# Output: 2917776695 times smaller than sending the data. The key service only sees the small wrapped key (illustrative size).
