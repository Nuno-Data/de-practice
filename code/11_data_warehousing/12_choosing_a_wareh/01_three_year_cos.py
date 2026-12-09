# Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric: Three-year cost, including people

def three_years(platform, people_fte, migration, salary=70_000):
    return round(3 * (platform + people_fte * salary) + migration)

print(three_years(100_000, 1.5, 0), three_years(120_000, 1.0, 40_000))

# Output: 615000 610000. The platform that looks more expensive is slightly cheaper overall, under these assumptions.
