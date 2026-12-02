# S3: Python: duplicate event protection

seen, processed = set(), []
for key, version in [("a.json", "v1"), ("a.json", "v1"), ("a.json", "v2")]:
    if (key, version) not in seen:
        seen.add((key, version))
        processed.append(version)
print(processed)

# Output: ['v1', 'v2']
