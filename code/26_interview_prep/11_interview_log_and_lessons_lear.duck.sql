-- Interview Log and Lessons Learned

-- SQL: the same log as a table
CREATE TABLE interview_log AS SELECT * FROM (VALUES ('2026-11-02', 'Acme', 'tech screen', 'SQL', 4), ('2026-11-02', 'Acme', 'tech screen', 'Spark', 2), ('2026-11-15', 'Beta', 'onsite', 'Design', 3), ('2026-11-15', 'Beta', 'onsite', 'Behavioral', 2), ('2026-11-28', 'Gamma', 'onsite', 'Spark', 3)) AS t(day, company, stage, topic, score);
SELECT topic, count(*) AS times, round(avg(score), 1) AS avg_score FROM interview_log GROUP BY topic ORDER BY avg_score, topic;
-- Result: Behavioral 1 2.0, Spark 2 2.5, Design 1 3.0, SQL 1 4.0. Spark came up twice and scored low: the clearest priority. Company names are examples.
