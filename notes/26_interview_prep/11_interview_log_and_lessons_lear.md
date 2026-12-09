# Interview Log and Lessons Learned

## Overview

Each interview is data. Logging every interview, what was asked, how you answered and what feedback you got turns random experience into a **feedback loop**: you see which topics come up again, where you lose points, and which stories work. Write the log entry the same day, while you still remember the questions.

**What to record after each interview**

- Company, role, stage, date, interviewers' roles
- Every question you remember, with your answer quality from 1 to 5
- What went well and what went badly, in one sentence each
- Feedback received, if any
- Follow-up actions: topics to study, stories to improve, questions to ask next time

**Reviewing the log**

- Once a week: count topics, find the lowest scores, update the study plan
- Before each new interview: reread entries for similar companies and stages
- After an offer or rejection: write what decided it, as far as you know

| Pattern in the log | What it usually means | Action |
|---|---|---|
| Same topic scores low several times | A real knowledge gap | Study the topic and practice aloud |
| Good technical rounds, rejected after behavioral | Stories lack impact or ownership | Rewrite STAR stories with numbers |
| Run out of time in design | No time plan | Use the six-step timings with a timer |
| Fail live coding but solve it later | Pressure, not knowledge | More timed practice and mock interviews |
| Few interviews from many applications | CV or targeting problem | Tailor CV, use referrals |

## Questions

1. Which questions came up most often in your last five interviews?
1. Which topic has the lowest average score?
1. Which story worked best, and why?
1. What will you do differently in the next interview?

## Answers

**Python: find the weakest topics from the log**

```python
log = [("SQL", 4), ("Spark", 2), ("Design", 3), ("SQL", 5), ("Spark", 3), ("Behavioral", 2), ("Design", 2), ("Python", 4)]
scores = {}
for topic, s in log:
    scores.setdefault(topic, []).append(s)
avg = {t: sum(v) / len(v) for t, v in scores.items()}
print(sorted(avg.items(), key=lambda kv: kv[1])[:3])
```

**Output:** [('Behavioral', 2.0), ('Spark', 2.5), ('Design', 2.5)]. Next week goes to behavioral stories, Spark and design practice. Equal averages keep their first-seen order, because sorted is stable.

**SQL: the same log as a table**

```sql
CREATE TABLE interview_log AS SELECT * FROM (VALUES ('2026-11-02', 'Acme', 'tech screen', 'SQL', 4), ('2026-11-02', 'Acme', 'tech screen', 'Spark', 2), ('2026-11-15', 'Beta', 'onsite', 'Design', 3), ('2026-11-15', 'Beta', 'onsite', 'Behavioral', 2), ('2026-11-28', 'Gamma', 'onsite', 'Spark', 3)) AS t(day, company, stage, topic, score);
SELECT topic, count(*) AS times, round(avg(score), 1) AS avg_score FROM interview_log GROUP BY topic ORDER BY avg_score, topic;
```

**Result:** Behavioral 1 2.0, Spark 2 2.5, Design 1 3.0, SQL 1 4.0. Spark came up twice and scored low: the clearest priority. Company names are examples.

**Lessons that many candidates learn the hard way**

- Ask clarifying questions even when the problem looks simple
- Say your approach before coding, then code
- Test your SQL with ties, NULLs and duplicates before saying "done"
- In design, give numbers early and leave time for operations
- In behavioral rounds, say "I" and give results
- Send a short thank-you note and ask for feedback when rejected

## Mistakes to Avoid

- Not writing anything down and repeating the same mistakes
- Only logging failures and not what worked
- Taking one rejection as a verdict on your ability
- Logging without changing the study plan

## Practice Log

| Date | Company | Stage | Topics asked | Score from 1 to 5 | Lesson |
|---|---|---|---|---|---|
| example | Example Ltd | Technical screen | SQL windows, Spark joins | 3 | Explain broadcast joins with numbers |

**Weekly review checklist**

- Update topic averages
- Choose the two weakest topics for next week
- Rewrite one STAR story
- Schedule one mock interview

## Links

- Interview Process and Study Plan
- Behavioral Questions and STAR Stories
- Project Retrospectives
