# Event Hubs: How long until data is lost

retention_hours, lag_hours, growth_per_hour = 168, 30, 0.5
print((retention_hours - lag_hours) / growth_per_hour)

# Output: 276.0 hours until the oldest unread event expires, if lag grows at this rate
