# Consumers and Consumer Groups: The timeout loop

def outcome(records, ms_each, max_poll_ms):
    return "progress" if records * ms_each <= max_poll_ms else "rebalance, batch repeated"

print(outcome(500, 1000, 300_000), "|", outcome(200, 1000, 300_000))

# Output: rebalance, batch repeated | progress. With 500 records of one second and a limit of 5 minutes, it never advances.
