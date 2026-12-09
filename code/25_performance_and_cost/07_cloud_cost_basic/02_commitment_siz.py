# Cloud Cost Basics and FinOps: Commitment sizing from hourly usage

hourly_vcpu = [40, 42, 38, 45, 120, 130, 41, 39, 44, 40, 125, 43]
baseline = sorted(hourly_vcpu)[len(hourly_vcpu) // 10]
print(baseline, min(hourly_vcpu))

# Output: 39 38. Commit to about the usage you have almost all the time (here near the 10th percentile), and cover the peaks with on-demand or spot capacity.
