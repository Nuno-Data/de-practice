# Behavioral Questions and STAR Stories

## Overview

Behavioral rounds decide many offers. Interviewers look for **ownership, impact, collaboration, handling failure, learning and judgment**. Answer with **STAR**: Situation (short context), Task (your responsibility), Action (what you did, most of the time), Result (numbers and what you learned). Prepare eight to ten real stories that each cover several themes, and adapt them to the question.

| Part | Share of the answer | Tips |
|---|---|---|
| Situation | 10 to 15 percent | One or two sentences: team, system, problem |
| Task | 10 percent | Your goal or responsibility, not the team's |
| Action | 50 to 60 percent | "I" not "we": decisions, trade-offs, how you convinced people |
| Result | 15 to 20 percent | Numbers (time, cost, quality, users), plus a lesson |

**Story bank: themes to cover**

| Theme | Example story to prepare |
|---|---|
| Biggest technical achievement | A migration or pipeline you led |
| Failure or mistake | A bad deployment or data incident and what changed after |
| Conflict or disagreement | A design debate with a colleague or stakeholder |
| Ambiguity | A vague request turned into clear requirements |
| Tight deadline | Prioritizing scope to deliver on time |
| Influence without authority | Getting another team to adopt a data contract |
| Improving quality or reliability | Adding tests, monitoring or SLAs |
| Learning something fast | A new tool or domain learned for a project |
| Helping others | Mentoring, documentation, onboarding |

**Sample story in STAR form**

- Situation: daily finance tables were late twice a week, and the finance team made decisions on old numbers
- Task: I owned the pipeline and had to meet a 07:00 deadline
- Action: I measured each step, found a full reload of a 900 million row table, changed it to an incremental MERGE with a 3-day lookback, added freshness alerts and a runbook, and agreed the change with finance
- Result: runtime fell from 3 hours to 25 minutes, the deadline was met on every day of the next quarter, and compute cost fell by about 40 percent

## Questions

1. Tell me about a time you made a mistake.
1. Tell me about a conflict with a colleague or stakeholder.
1. Describe a project you are most proud of.
1. Tell me about a time you had to deliver with unclear requirements.
1. How do you prioritize when several teams want something from you?
1. Tell me about a time you improved data quality.
1. Why are you leaving your current job?

## Answers

**1. A mistake.**

**Strong answer:** Choose a real mistake with real impact, own it without blaming others, focus on how you detected and fixed it, and what you changed so it cannot happen again. "I deployed a change that doubled revenue in a dashboard because of a join on a non-unique key. I rolled back within an hour, informed the users, and added uniqueness tests and a row-count comparison to our CI. Since then every model has key tests."

**Trap:** a fake weakness such as "I work too hard".

**2. A conflict.**

**Strong answer:** Show that you listened, used data to decide, and kept the relationship. "An analyst wanted a real-time dashboard. I asked what decisions it supported and learned they looked at it twice a day. I showed that hourly updates cost a tenth of streaming, we agreed on hourly with an alert for big changes, and they later asked me to help on their next project."

**3. Prioritizing.**

**Strong answer:** Make the requests and their impact visible, agree priorities with the managers involved, communicate what will not be done and when, and protect time for reliability work.

**4. Unclear requirements.**

**Strong answer:** I write down assumptions, show a quick prototype or sample output to the requester early, and confirm the metric definitions before building pipelines.

**5. Why are you leaving?**

**Strong answer:** Be positive and forward-looking: the scope or technology you want to grow into, which this role offers. Never criticize your current employer.

**Python: check that your story bank covers every theme**

```python
stories = {"migration": {"achievement", "deadline", "influence"}, "bad deploy": {"failure", "quality"}, "dashboard debate": {"conflict", "ambiguity"}, "mentoring": {"helping"}}
themes = {"achievement", "failure", "conflict", "ambiguity", "deadline", "influence", "quality", "learning", "helping"}
covered = set().union(*stories.values())
print(sorted(themes - covered))
```

**Output:** ['learning']. One theme has no story yet: prepare one before the interview.

## Mistakes to Avoid

- Saying "we" for everything, so your part is invisible
- Stories without results or numbers
- Long situations and short actions
- Blaming others in conflict or failure stories
- Inventing stories: follow-up questions expose them

## Practice Log

| Date | Question | Story used | Feedback | Next step |
|---|---|---|---|---|
| example | Tell me about a failure | Bad deploy | Result was vague | Add the time to recovery and the new tests |

## Links

- Interview Process and Study Plan
- Interview Log and Lessons Learned
