-- Error Handling, Retries and Dead Letters

-- SQL: enforce a reject threshold
CREATE TABLE load_results (run_id TEXT, accepted INTEGER, rejected INTEGER);
INSERT INTO load_results VALUES ('r1', 98, 2), ('r2', 80, 20);
SELECT run_id, CASE WHEN 1.0 * rejected / (accepted + rejected) <= 0.05 THEN 'publish' ELSE 'stop' END AS decision
FROM load_results ORDER BY run_id;
-- Result: r1 publish, r2 stop
