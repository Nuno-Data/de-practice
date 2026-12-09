-- Terraform in CI and Best Practices

-- Cost difference per pull request
CREATE TABLE cost AS SELECT * FROM (VALUES ('google_container_node_pool.batch', 0.0, 612.0), ('google_bigquery_reservation.prod', 1460.0, 2920.0), ('google_storage_bucket.raw', 23.0, 23.0)) AS t(address, before_eur, after_eur);
SELECT SUM(after_eur - before_eur) AS monthly_increase, arg_max(address, after_eur - before_eur) AS biggest FROM cost;
-- Result: 2072.0 euros a month more, mostly from the BigQuery reservation. Illustrative prices; reviewers see the cost before approving.
