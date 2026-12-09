-- MLflow Basics

-- Point-in-time join prevents leakage
CREATE OR REPLACE TABLE labels AS SELECT * FROM (VALUES (1, DATE '2026-01-10', 1)) AS t(customer, label_at, churned);
CREATE OR REPLACE TABLE feat AS SELECT * FROM (VALUES (1, DATE '2026-01-05', 8), (1, DATE '2026-01-12', 0)) AS t(customer, known_at, logins);
SELECT (SELECT ARG_MAX(logins, known_at) FROM feat WHERE customer = 1) AS leaking,
       (SELECT ARG_MAX(f.logins, f.known_at) FROM feat AS f JOIN labels AS l USING (customer) WHERE f.known_at <= l.label_at) AS correct;
-- Result: 0 leaks a value from after the label, and 8 is what was known.
