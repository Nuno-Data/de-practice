# RDS and Aurora: Average sessions against vCPUs

samples = [3, 5, 12, 14, 13, 4]
vcpu = 8
over = [s for s in samples if s > vcpu]
print(round(sum(samples) / len(samples), 1), len(over), max(samples) - vcpu)

# Output: 8.5 3 6. At the peak six sessions wait, although the average looks almost fine.
