# Data Classification: Python: Luhn check reduces false positives

def luhn(number):
    digits = [int(d) for d in number][::-1]
    total = sum(d if i % 2 == 0 else (d * 2 - 9 if d * 2 > 9 else d * 2) for i, d in enumerate(digits))
    return total % 10 == 0

print(luhn("4111111111111111"), luhn("1234567812345678"))

# Output: True False. The second number looks like a card but is not valid.
