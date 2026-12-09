# Jinja and Macros: Guard a value that enters SQL

ALLOWED = {"paid", "cancelled"}

def status_filter(value):
    if value not in ALLOWED:
        raise ValueError("not allowed")
    return f"status = '{value}'"

print(status_filter("paid"))
try:
    status_filter("x' OR 1=1 --")
except ValueError as e:
    print(e)

# Output: status = 'paid', then not allowed
