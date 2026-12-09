# Kinesis and MSK: Python: consumer checkpoint

records, checkpoint = [(10, "a"), (11, "b"), (12, "c")], 11
print([value for sequence, value in records if sequence > checkpoint])

# Output: ['c']
