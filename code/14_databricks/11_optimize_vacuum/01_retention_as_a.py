# OPTIMIZE, VACUUM and Liquid Clustering: Retention as a decision

def choose_retention(recovery_days, longest_job_h, slowest_consumer_h, table_tb, rewritten):
    days = max(recovery_days, longest_job_h / 24, slowest_consumer_h / 24)
    return days, round(table_tb * rewritten * days, 1)

print(choose_retention(7, 30, 72, 2, 0.3), choose_retention(30, 30, 72, 2, 0.3))

# Output: (7, 4.2) (30, 18.0). Days and extra TB for a 2 TB table.
