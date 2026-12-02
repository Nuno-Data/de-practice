# Choosing a Warehouse: BigQuery, Redshift, Snowflake, Synapse and Fabric: Python: compare pricing assumptions

scans = [(100, 0.2), (20, 2)]
tebibytes = sum(queries * size for queries, size in scans)
on_demand, reserved = tebibytes * 6, 350
print(tebibytes, on_demand, "reserved" if reserved < on_demand else "on demand")

# Output: 60.0 360.0 reserved with illustrative prices
