# Trade-offs and Decision Records: Total cost of ownership: managed versus self-hosted

def yearly_cost(infra_usd_month, engineer_fte, fte_cost=120_000):
    return infra_usd_month * 12 + engineer_fte * fte_cost

managed = yearly_cost(9_000, 0.2)
self_hosted = yearly_cost(4_000, 1.0)
print(managed, self_hosted)

# Output: 132000.0 168000.0. Illustrative numbers: the cheaper infrastructure costs more once operating time is counted.
