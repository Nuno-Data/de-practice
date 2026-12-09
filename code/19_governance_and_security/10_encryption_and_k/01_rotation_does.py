# Encryption and Key Management: Rotation does not re-encrypt old data

data = [{"file": "jan.parquet", "key_version": 1}, {"file": "feb.parquet", "key_version": 1}]
current = 2
data.append({"file": "mar.parquet", "key_version": current})
compromised = 1
print([d["file"] for d in data if d["key_version"] == compromised])

# Output: ['jan.parquet', 'feb.parquet']. After a compromise these files must be re-encrypted, rotation alone does not fix them.
