# Error Handling and Logging: Log an exception with its traceback

import io, logging

stream = io.StringIO()
logger = logging.getLogger("errors")
logger.addHandler(logging.StreamHandler(stream))
try:
    1 / 0
except ZeroDivisionError:
    logger.exception("calculation failed")
print("Traceback" in stream.getvalue())

# Output: True
