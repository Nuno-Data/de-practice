# Connecting to Databases: Allow only known column names

allowed = {"date": "order_date", "total": "total"}

def order_clause(choice):
    if choice not in allowed:
        raise ValueError("unsupported sort")
    return f"ORDER BY {allowed[choice]}"

print(order_clause("total"))

# Output: ORDER BY total
