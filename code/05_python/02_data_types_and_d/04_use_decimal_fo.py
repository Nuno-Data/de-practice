# Data Types and Data Structures: Use Decimal for money

from decimal import Decimal

print(0.1 + 0.2 == 0.3)
print(Decimal("0.1") + Decimal("0.2") == Decimal("0.3"))

# Output: False, then True
