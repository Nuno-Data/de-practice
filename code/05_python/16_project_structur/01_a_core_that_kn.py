# Project Structure and Packaging: A core that knows nothing about the world

def daily_revenue(orders):
    totals = {}
    for o in orders:
        if o["status"] == "paid":
            totals[o["day"]] = totals.get(o["day"], 0) + o["total"]
    return totals

def run(read, write, day):
    result = daily_revenue(read(day))
    write(day, result)
    return result

store = {}
orders = [{"day": "d1", "status": "paid", "total": 5}, {"day": "d1", "status": "new", "total": 9}]
print(run(lambda d: orders, store.__setitem__, "d1"), store)

# Output: {'d1': 5} {'d1': {'d1': 5}}. The same run function works with S3, a database or this in-memory fake.
