# Functions, Arguments and Scope: Compose small functions

from functools import reduce

def strip(value):
    return value.strip()

def lower(value):
    return value.lower()

steps = [strip, lower]
print(reduce(lambda value, step: step(value), steps, "  PORTO "))

# Output: porto
