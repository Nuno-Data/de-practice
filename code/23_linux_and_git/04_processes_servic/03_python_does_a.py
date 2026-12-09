# Processes, Services and cron: Python: does a cron expression match a time

from datetime import datetime

def field_ok(expr, value):
    if expr == "*":
        return True
    if expr.startswith("*/"):
        return value % int(expr[2:]) == 0
    if "-" in expr:
        lo, hi = map(int, expr.split("-"))
        return lo <= value <= hi
    return value in {int(x) for x in expr.split(",")}

def matches(cron, t):
    m, h, dom, mon, dow = cron.split()
    return all([field_ok(m, t.minute), field_ok(h, t.hour), field_ok(dom, t.day), field_ok(mon, t.month), field_ok(dow, t.isoweekday() % 7)])

t = datetime(2026, 12, 4, 6, 0)
print(matches("0 6 * * 1-5", t), matches("0 6 * * 0,6", t), matches("*/15 * * * *", t))

# Output: True False True. 4 December 2026 is a Friday, so the weekday schedule runs.
