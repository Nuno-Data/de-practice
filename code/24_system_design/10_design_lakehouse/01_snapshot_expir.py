# Design: Lakehouse on the Cloud: Snapshot expiry keeps storage in check

snapshots_per_day, days_kept, mb_rewritten_per_snapshot = 96, 7, 300
retained_gb = snapshots_per_day * days_kept * mb_rewritten_per_snapshot / 1024
never_expired_tb_year = snapshots_per_day * 365 * mb_rewritten_per_snapshot / 1024 / 1024
print(round(retained_gb), round(never_expired_tb_year, 1))

# Output: 197 10.0. With 7 days of snapshots about 197 GB of old files are kept; without expiry, about 10 TB of unreachable history accumulates per year for one busy table.
