-- DevOps and DataOps Principles

-- Speed and stability together
CREATE TABLE teams AS SELECT * FROM (VALUES ('A', 60, 0.05), ('B', 4, 0.30), ('C', 20, 0.10)) AS t(team, deploys_month, failure_rate);
SELECT team, deploys_month, failure_rate, CAST(deploys_month * failure_rate AS DECIMAL(5,1)) AS failures FROM teams ORDER BY deploys_month DESC;
-- Result: team A deploys 60 times with 5 percent failures, team B 4 times with 30 percent. Illustrative numbers in the pattern the research describes: frequent small changes fail less often each.
