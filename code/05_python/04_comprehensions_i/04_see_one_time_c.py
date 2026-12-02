# Comprehensions, Iterators and Generators: See one-time consumption

values = (n * n for n in range(3))
print(list(values), list(values))

# Output: [0, 1, 4] []
