# Types of Data Tests: A test that cannot fail

rows = [{"id": 1}, {"id": 1}]
deduped = list({r["id"]: r for r in rows}.values())
print(len(deduped) == len({r["id"] for r in deduped}), len(rows) == len({r["id"] for r in rows}))

# Output: True False. Testing after deduplication always passes. Test the input or the grain upstream.
