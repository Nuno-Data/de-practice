# Data Quality Dimensions: Valid but not accurate

from datetime import date

birth = date(2001, 1, 1)
valid = date(1900, 1, 1) <= birth <= date.today()
share_jan_first = 0.31
print(valid, share_jan_first > 0.05)

# Output: True True. Each date is valid, but 31 percent on 1 January shows a default value.
