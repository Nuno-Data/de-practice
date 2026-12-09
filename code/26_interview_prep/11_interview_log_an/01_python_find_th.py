# Interview Log and Lessons Learned: Python: find the weakest topics from the log

log = [("SQL", 4), ("Spark", 2), ("Design", 3), ("SQL", 5), ("Spark", 3), ("Behavioral", 2), ("Design", 2), ("Python", 4)]
scores = {}
for topic, s in log:
    scores.setdefault(topic, []).append(s)
avg = {t: sum(v) / len(v) for t, v in scores.items()}
print(sorted(avg.items(), key=lambda kv: kv[1])[:3])

# Output: [('Behavioral', 2.0), ('Spark', 2.5), ('Design', 2.5)]. Next week goes to behavioral stories, Spark and design practice. Equal averages keep their first-seen order, because sorted is stable.
