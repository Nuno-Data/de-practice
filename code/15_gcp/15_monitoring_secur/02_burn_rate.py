# Monitoring, Security and Certification: Burn rate

def burn(error_share, slo):
    return round(error_share / (1 - slo), 1)

print(burn(0.02, 0.999), burn(0.0005, 0.999))

# Output: 20.0 0.5. At 20 the monthly budget is gone in about 1.5 days. At 0.5 nothing urgent happens.
