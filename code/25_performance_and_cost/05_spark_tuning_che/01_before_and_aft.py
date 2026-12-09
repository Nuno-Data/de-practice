# Spark Tuning Checklist: Before and after shuffle size with broadcasting

big_gb, small_gb = 400, 0.03
shuffle_join = big_gb + small_gb
broadcast_join = small_gb * 200
print(shuffle_join, broadcast_join)

# Output: 400.03 6.0. A sort-merge join shuffles both sides; broadcasting copies the 30 MB table to 200 executors (6 GB of network in total) and does not move the 400 GB side at all.
