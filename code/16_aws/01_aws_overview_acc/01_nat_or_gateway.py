# AWS Overview: Accounts, Regions, Billing: NAT or gateway endpoint

tb_day, nat_per_gb = 10, 0.045
daily = tb_day * 1000 * nat_per_gb
print(round(daily), round(daily * 30), 0)

# Output: 450 13500 0. Illustrative processing cost per day and month through NAT, and through an S3 gateway endpoint.
