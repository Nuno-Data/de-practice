# Functions, Arguments and Scope: Create a configured function

from functools import partial

def convert(amount, rate):
    return round(amount * rate, 2)

to_dollars = partial(convert, rate=1.1)
print(to_dollars(20))

# Output: 22.0. The rate is illustrative.
