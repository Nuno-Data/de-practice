# Managed Service for Apache Spark (formerly Dataproc): Forgotten cluster

nodes, hourly, hours_used_per_day = 20, 0.40, 3
always = nodes * hourly * 24 * 30
ephemeral = nodes * hourly * hours_used_per_day * 30
print(round(always), round(ephemeral), round(100 * (1 - ephemeral / always), 1))

# Output: 5760 720 87.5. Illustrative price, with the percentage saved by deleting the cluster after use.
