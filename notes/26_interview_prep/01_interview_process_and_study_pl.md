# Interview Process and Study Plan

## Overview

Data engineering interviews test four things: **can you write correct SQL and Python under time pressure**, **do you understand how data systems work** (modeling, Spark, pipelines, streaming, cloud), **can you design a system and defend trade-offs**, and **will you be a good colleague** (ownership, communication, learning). Most processes follow the same stages, so you can prepare for each one deliberately instead of reading at random.

| Stage | Typical length | What is tested | How to prepare |
|---|---|---|---|
| Recruiter call | 20 to 30 min | Motivation, salary range, notice period, visa, basics | A 60-second introduction, a clear reason for this company, your range |
| Hiring manager call | 30 to 45 min | Experience depth, ownership, fit with the team | Two or three project stories with numbers |
| Online assessment or live coding | 45 to 90 min | SQL and Python correctness and speed | Timed practice on realistic data problems |
| Technical deep dive | 45 to 60 min | Concepts: modeling, Spark, pipelines, cloud | Explain why, not only what; draw diagrams |
| System design | 45 to 60 min | End-to-end design and trade-offs | The six-step framework on several cases |
| Take-home assignment | 2 to 8 hours | Code quality, tests, documentation | A clean template repository ready to reuse |
| Behavioral or values | 30 to 60 min | Ownership, conflict, failure, impact | Eight to ten STAR stories |

**What interviewers score**

- Correctness first, then clarity, then speed
- Thinking aloud: they score the process, not only the final answer
- Asking clarifying questions before coding or designing
- Testing your own answer with edge cases: NULLs, duplicates, empty input, ties
- Honest limits: "I have not used that, but here is how I would reason about it"

**An eight-week study plan (about 10 hours a week)**

| Week | Focus | Daily habit |
|---|---|---|
| 1 | SQL: joins, aggregation, window functions | 3 SQL problems |
| 2 | SQL: patterns (dedup, gaps and islands, running totals), query plans | 3 SQL problems |
| 3 | Python: data structures, strings, dictionaries, generators, files | 2 Python problems |
| 4 | Data modeling: star schema, grain, SCD, normalization | Model one business case |
| 5 | Spark and distributed processing, file formats, partitioning | Explain one concept aloud |
| 6 | Pipelines, orchestration, streaming, data quality | One design question |
| 7 | Cloud services and system design | Two full timed designs |
| 8 | Behavioral stories, mock interviews, weak areas | One mock interview |

**Before the interview**

- Read the job description and mark every tool and responsibility; prepare one story or example for each
- Research the company's product, data and stack (engineering blog, job posts, talks)
- Prepare questions for them: team size, on-call, data stack, biggest data problem, how success is measured

## Questions

1. Walk me through your background in two minutes.
1. Why do you want to be a data engineer, and why this company?
1. What is the most complex pipeline you have built?
1. What does your ideal data team look like?
1. What questions do you have for us?

## Answers

**Walk me through your background in two minutes.**

**Strong answer:** Use present, past, future. Present: "I am a data engineer working on batch and streaming pipelines with Python, SQL, Spark and AWS." Past: two achievements with numbers, such as "I moved 40 nightly jobs to incremental loads and cut runtime from 5 hours to 50 minutes". Future: why this role is the logical next step: "I want to work on a larger streaming platform, which is what your team is building."

**Trap:** reading your CV line by line, or talking for ten minutes.

**Why this company?**

**Strong answer:** Connect three things: their product or data problem (from research), the stack or challenges in the job description, and what you want to learn or contribute. Specific beats generic: "Your engineering blog post about moving to Iceberg matches the migration I led."

**What questions do you have for us?**

**Strong answer:** Always ask two or three. Good ones: what does a successful first six months look like, what is the biggest data problem the team faces, how are on-call and incidents handled, how do analysts and engineers work together, what would you change about the current platform.

**Trap:** "No, I think everything was covered."

**Python: track study progress against the plan**

```python
plan = {"sql": 40, "python": 30, "modeling": 15, "spark": 15, "design": 10, "behavioral": 10}
done = {"sql": 34, "python": 12, "modeling": 15, "spark": 4, "design": 6, "behavioral": 2}
pct = {k: round(100 * done[k] / plan[k]) for k in plan}
print(sorted(pct, key=pct.get)[:3], pct["sql"])
```

**Output:** ['behavioral', 'spark', 'python'] 85. Spend the next week on the three weakest areas, not on SQL again.

## Mistakes to Avoid

- Studying only what you already like (often SQL) and skipping design and behavioral
- Reading answers instead of practicing aloud and under a timer
- Not researching the company and the stack
- Memorizing definitions without being able to give an example from your work
- Applying without a tailored CV for the role

## Practice Log

| Date | Topic | Exercise | Result | Next step |
|---|---|---|---|---|
| example | SQL windows | Top 3 per group, timed 15 min | Solved in 12 min, missed ties | Practice RANK versus ROW_NUMBER |

**How to use this log**

- Add one row after every practice session or mock interview
- Write the mistake in one sentence and the fix you will practice
- Review the log every Sunday and adjust next week's plan

## Links

- Behavioral Questions and STAR Stories
- Interview Log and Lessons Learned
- System Design Framework
