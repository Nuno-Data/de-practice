# Environments and Package Management: Check which environment is running

import sys

print(sys.prefix != sys.base_prefix)

# Output: True inside a virtual environment, otherwise False
