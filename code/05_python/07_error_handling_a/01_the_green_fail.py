# Error Handling and Logging: The green failure

import subprocess, sys

bad = "try:\n    1/0\nexcept Exception as e:\n    print('error', e)"
good = "import sys\ntry:\n    1/0\nexcept ZeroDivisionError as e:\n    print('error', e, file=sys.stderr)\n    sys.exit(1)"
for code in (bad, good):
    print(subprocess.run([sys.executable, "-c", code], capture_output=True).returncode)

# Output: 0, then 1. The scheduler sees the first as a success.
