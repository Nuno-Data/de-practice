# Comprehensions, Iterators and Generators: Create a streaming pipeline

def read():
    yield from ["10", "bad", "30"]

def parse(values):
    for value in values:
        try:
            yield int(value)
        except ValueError:
            continue

print(sum(parse(read())))

# Output: 40. Production code should count or store rejected rows.
