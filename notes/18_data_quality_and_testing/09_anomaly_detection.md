# Anomaly Detection

## Summary

Anomaly detection finds **unusual values in metrics** such as row counts, null shares or totals, without writing a fixed rule for each. It complements, not replaces, explicit tests.

## Key Concepts

| Method | Idea | Good for |
|---|---|---|
| Fixed threshold | Hand-chosen limits | Known rules |
| Z-score | Distance from mean in standard deviations | Stable metrics |
| Median and MAD | Robust to outliers | Metrics with spikes |
| Seasonal comparison | Compare with same weekday or hour | Weekly patterns |
| Forecast | Predicted value with interval | Trends |

- Detect on metrics about data, not on every row
- Tune for few false alarms: people ignore noisy alerts
- Feedback: mark alerts as real or not to improve

## Deep Dive

**What to apply it to**

Not to every row of every table, but to metrics about data: row counts per load, null rate per column, distinct counts, sums of key measures, freshness, schema size. These are small time series, cheap to compute and store. Detecting on them catches unknown problems that no explicit rule covers, such as a slow drift in a category share after an app release.

**Z-score and its weakness**

Distance from the mean in standard deviations. Simple and good for stable, roughly normal metrics. But mean and standard deviation are pulled by outliers in the history: one past incident inflates the deviation and hides future problems. Also, with few points the estimate is unstable. Use at least 14 to 28 points, and exclude known incidents from the baseline.

**Robust statistics**

Median and median absolute deviation (MAD) ignore a few extreme values. Multiplying MAD by 1.4826 makes it comparable to a standard deviation for normal data. Interquartile range rules (below Q1 minus 1.5 IQR or above Q3 plus 1.5 IQR) are similar. These are the recommended defaults for data monitoring.

**Seasonality**

Most business metrics have daily and weekly cycles. Comparing Sunday with the average of the week gives false alarms every weekend. Options: compare with the same weekday or hour in previous weeks, compute residuals after removing a seasonal pattern, or use a forecasting model with prediction intervals. Holidays and campaigns need a calendar of known events.

**Trends**

A growing business makes old values unrepresentative. Use a rolling window of recent weeks, or ratios that are stable (rows per active customer). Forecast models with trend components handle this, such as exponential smoothing or Prophet-like models, or BigQuery ML and cloud anomaly detectors.

**Choosing the threshold**

The threshold sets the trade-off between missed problems and false alarms. Three standard deviations means about 0.3 percent false alarms per point for normal data. With 500 metrics checked hourly that is 36 alerts a day: too many. Raise thresholds, require two consecutive breaches, require a minimum absolute change (at least 100 rows), and rank alerts by importance of the asset. Measure precision of alerts with feedback from owners.

**Direction matters**

Fewer rows than usual often means data loss. More rows can mean duplicates or a real event. Null rate up is bad, down is usually fine. Use one-sided rules where the meaning is clear.

**Explaining an alert**

An alert that says "anomaly score 4.2" is ignored. Show the metric, the expected range, the history chart, the segment that changed most (for example one country), recent deployments or schema changes, and downstream impact from lineage. Explanation decides whether people act.

**Machine learning**

Isolation forests and autoencoders can detect unusual combinations across many metrics. They are harder to explain and tune. Start with robust statistics and seasonality, which solve most cases. Use machine learning when you have many correlated metrics and labeled incidents to validate.

**Distribution drift**

Beyond single numbers, compare distributions of a column between periods: population stability index, Kolmogorov-Smirnov statistic, or simple share per category. Important for machine learning features, where a shift changes predictions without any error.

**IQR rule**

```python
from statistics import quantiles

history = [100, 102, 98, 101, 99, 97, 103, 500]
q1, _, q3 = quantiles(history, n=4)
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
print(round(low, 1), round(high, 1), [x for x in (95, 140) if not low <= x <= high])
```

**Output:** 91.5 109.5 [140]. The old spike of 500 does not widen the range.

**Category share drift (population stability index)**

```python
from math import log

before = {"web": 0.6, "app": 0.3, "store": 0.1}
after = {"web": 0.4, "app": 0.5, "store": 0.1}
psi = sum((after[k] - before[k]) * log(after[k] / before[k]) for k in before)
print(round(psi, 3), "significant" if psi > 0.2 else "small")
```

**Output:** 0.183 small. A common rule of thumb calls above 0.2 a significant shift, so this one is close.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Data quality anomalies | Glue Data Quality anomaly detection | Knowledge Catalog data quality |
| Metric anomalies | CloudWatch anomaly detection | Cloud Monitoring |
| Custom models | SageMaker | BigQuery ML ML.DETECT_ANOMALIES |

## Examples

**Python: z-score**

```python
from statistics import mean, stdev

history = [1000, 980, 1020, 990, 1010, 1005, 995]
today = 1210
z = (today - mean(history)) / stdev(history)
print(round(z, 1), abs(z) > 3)
```

**Output:** 15.9 True

**Python: median and MAD resist a past spike**

```python
from statistics import median, mean, stdev

history = [100, 102, 98, 101, 99, 500]
today = 140
mad = median(abs(x - median(history)) for x in history)
print(round((today - mean(history)) / stdev(history), 1), round((today - median(history)) / (1.4826 * mad), 1))
```

**Output:** -0.2 17.8. The old spike hides the anomaly from the z-score, the robust score finds it.

**SQL: compare with the same weekday**

```sql
CREATE TABLE counts AS SELECT DATE '2026-11-02' + INTERVAL (i) DAY AS day, CASE WHEN dayofweek(DATE '2026-11-02' + INTERVAL (i) DAY) IN (0, 6) THEN 300 ELSE 1000 END AS n FROM range(28) t(i);
UPDATE counts SET n = 320 WHERE day = DATE '2026-11-26';
SELECT CAST(day AS DATE) AS day, n FROM counts c WHERE n < 0.7 * (SELECT AVG(n) FROM counts h WHERE dayofweek(h.day) = dayofweek(c.day) AND h.day < c.day) ORDER BY day;
```

**Result:** 2026-11-26 with 320 rows. Weekends with 300 are normal and not reported.

## Common Pitfalls

- Alerting on every small change
- Training on history that contains incidents
- Ignoring seasonality and holidays
- No explanation of why an alert fired

## Interview Questions

**1. Rules or anomaly detection?**

Rules for known requirements, anomaly detection for unknown problems. Use both.

**2. Why median and MAD?**

They are not pulled by past outliers, so thresholds stay meaningful.

**3. How do you reduce false alarms?**

Seasonal baselines, minimum effect size, several breaches before alerting, and feedback.

## Interview Answers in Depth

**How would you detect data problems no one wrote a test for?**

**Strong answer:** Collect metrics per load (rows, nulls, distinct counts, key sums), keep history, and apply robust seasonal anomaly detection with thresholds tuned for few false alarms. Alerts show expected range, the changing segment and lineage.

**Follow-up: how do you know it works?** Track alert precision with owner feedback and test by replaying past incidents.

**Why not just use three standard deviations?**

**Strong answer:** Outliers in history inflate the deviation, seasonality creates false alarms, and many metrics multiply false alarms. I use robust statistics, seasonal baselines and minimum effect sizes.

**Trap:** promising a model will catch everything without false alarms.

**Fewer or more rows: which is worse?**

**Strong answer:** Depends on the table, but fewer often means silent loss and more often means duplicates. I set direction-specific rules.

## Links

- Data Observability
- Data Profiling
