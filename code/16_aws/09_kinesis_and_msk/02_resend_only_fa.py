# Kinesis and MSK: Resend only failed records

def put(records, fail):
    return [r for r in records if r in fail]

sent = []
batch, fail = ["a", "b", "c"], {"b"}
failed = put(batch, fail)
sent += [r for r in batch if r not in failed]
sent += failed
naive = ["a", "c"] + batch
print(sorted(sent), len(naive) - len(set(naive)))

# Output: ['a', 'b', 'c'] 2. Resending the whole batch creates two duplicates.
