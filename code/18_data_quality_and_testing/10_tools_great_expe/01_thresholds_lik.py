# Tools: Great Expectations, Soda, dbt Tests: Thresholds like warn_if and error_if

def status(failures, warn_if=0, error_if=100):
    return "error" if failures > error_if else "warn" if failures > warn_if else "pass"

print([status(n) for n in (0, 12, 400)])

# Output: ['pass', 'warn', 'error']. Small problems notify, large ones block.
