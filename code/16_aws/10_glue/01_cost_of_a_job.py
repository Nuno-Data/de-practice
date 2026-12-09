# Glue: Cost of a job

def glue_cost(workers, dpu_per_worker, minutes, price=0.44):
    return round(workers * dpu_per_worker * max(1, minutes) / 60 * price, 3)

print(glue_cost(10, 1, 6), glue_cost(10, 1, 0.5), round(0.0625 * 6 / 60 * 0.44, 4))

# Output: 0.44 0.073 0.0028. Ten workers for 6 minutes, the one-minute minimum, and a Python shell of 1/16 DPU for 6 minutes. Illustrative price.
