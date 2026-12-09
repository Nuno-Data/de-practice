# Operations, Monitoring and Consumer Lag: When will data be lost?

def hours_until_loss(age_h, retention_h, growth_per_hour):
    return None if growth_per_hour <= 0 else round((retention_h - age_h) / growth_per_hour, 1)

print(hours_until_loss(120, 168, 0.5), hours_until_loss(120, 168, -0.2))

# Output: 96.0 None. In the first case four days remain, in the second the consumer is catching up.
