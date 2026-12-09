# CV, LinkedIn and Portfolio

## Overview

Your CV, LinkedIn profile and portfolio decide whether you get interviews at all. Recruiters scan a CV in seconds, and many companies use applicant tracking systems that search for keywords. A strong data engineering CV is **one to two pages, tailored to the role, full of measurable results**, and lists the tools that match the job description. The portfolio proves you can build things end to end.

| Section | What to include |
|---|---|
| Header | Name, city or region, email, LinkedIn and GitHub links |
| Summary | Two or three lines: role, years, main stack, what you are good at |
| Skills | Grouped: languages, processing, storage, cloud, orchestration, tools |
| Experience | Most recent first; three to five bullets per role with results |
| Projects | Two or three portfolio projects with links, if experience is short |
| Education and certifications | Degree, relevant certifications with year |

**Writing strong bullets**

- Formula: action verb, what you built or changed, technology, measurable result
- Weak: "Responsible for ETL pipelines"
- Strong: "Rebuilt 40 nightly Airflow pipelines as incremental dbt models on BigQuery, cutting runtime from 5 hours to 50 minutes and cost by 35 percent"
- Use numbers: data volume, runtime, cost, number of users or pipelines, error rates

**LinkedIn**

- Headline with role and stack, for example "Data Engineer: Python, SQL, Spark, AWS, dbt"
- About section in first person with two achievements and what you are looking for
- Skills that match job descriptions, and a link to your GitHub portfolio
- Open to work settings visible to recruiters if you are searching

**Portfolio on GitHub**

- Two to four well-finished projects beat twenty half-finished ones
- Each with a README: problem, architecture diagram, how to run, tests, results, lessons
- Realistic data, tests, CI, infrastructure as code, no secrets

## Questions

1. Walk me through your CV.
1. Which project on your CV are you most proud of, and what exactly did you do?
1. I see you used Kafka: how many partitions did your topics have and why?
1. Why is there a gap in your CV?
1. Tell me about the portfolio project on your GitHub.

## Answers

**1. Walk me through your CV.**

**Strong answer:** Two minutes, recent roles first, one achievement with numbers per role, and a sentence connecting it to this job. Do not read the bullets.

**2. Deep questions about a tool on your CV.**

**Strong answer:** Expect detail on every tool listed. If you list Kafka, be ready for partitions, consumer groups, offsets and delivery semantics. List only what you can discuss for ten minutes, or say "basic" or "used in a project".

**3. A gap in the CV.**

**Strong answer:** One honest sentence and what you did during it (study, projects, family, health), then move on to what you can offer now.

**4. Your portfolio project.**

**Strong answer:** Explain the problem, the architecture and why you chose each part, the hardest problem and how you solved it, how you tested it, and what you would do next. Have the repository open and know the code.

**Python: check a CV against a job description**

```python
import re

job = "We use Python, SQL, Airflow, dbt, Snowflake and AWS. Kafka is a plus. Terraform experience required."
cv = "Python, SQL, Spark, Airflow, dbt, BigQuery, GCP, Terraform, Docker"
norm = lambda s: {w.lower() for w in re.findall(r"[A-Za-z]+", s)}
tools = ["python", "sql", "airflow", "dbt", "snowflake", "aws", "kafka", "terraform"]
print([t for t in tools if t in norm(job) and t not in norm(cv)])
```

**Output:** ['snowflake', 'aws', 'kafka']. Add these only if true; otherwise mention the closest experience (BigQuery for Snowflake, GCP for AWS) in the summary or cover letter.

## Mistakes to Avoid

- Long lists of responsibilities without results
- Listing every tool you have ever touched
- One generic CV for every application
- Spelling errors and inconsistent dates or formatting
- Personal data that is not needed (photo, birth date) in markets where it is not expected
- Portfolio repositories without README, tests, or with committed secrets

## Practice Log

| Date | Application or version | Change made | Response | Next step |
|---|---|---|---|---|
| example | CV version 3 | Added numbers to every bullet | Two recruiter calls | Tailor summary per role |

## Links

- Portfolio and README Checklist
- Project Ideas
