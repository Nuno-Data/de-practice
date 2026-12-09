# RDS and Aurora: Match failure and remedy

remedy = {"zone lost": "Multi-AZ failover", "dropped table": "point-in-time restore", "slow reports": "read replica or warehouse", "region lost": "cross-region replica or backup copy"}
print(remedy["dropped table"], "|", remedy["zone lost"])

# Output: point-in-time restore | Multi-AZ failover
