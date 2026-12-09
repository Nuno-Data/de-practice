# API Ingestion: How long will it take?

def hours(records, per_page, requests_per_second):
    return round(-(-records // per_page) / requests_per_second / 3600, 2)

print(hours(500_000, 1, 10), hours(500_000, 100, 10))

# Output: 13.89 hours with one call per record, and 0.14 hours with pages of 100
