# Shuffles and Data Skew: Average is not distribution

tasks = [8] * 199 + [1500]
tasks.sort()
print(sum(tasks) / len(tasks), tasks[len(tasks) // 2], tasks[-1])

# Output: the average is 15.46 seconds and the median 8, but the stage takes 1500.
