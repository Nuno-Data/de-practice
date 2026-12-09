# Text Processing: grep, sed, awk

## Summary

grep finds lines, sed edits streams, awk processes columns, and **pipes combine them with sort, uniq, cut, head and wc**. With these tools you can answer many questions about logs and CSV files in seconds, without writing a program.

## Key Concepts

| Tool | Typical use |
|---|---|
| grep | grep -i "error" app.log, -v invert, -c count, -r recursive, -E extended regex, -o only the match |
| sed | sed 's/old/new/g', -n '10,20p' print lines, -i edit in place |
| awk | awk -F, '{s+=$3} END {print s}', columns $1, $2, NR line number |
| cut | cut -d, -f1,3 select columns |
| sort | sort -t, -k2,2n numeric sort by column 2, -u unique, -h human sizes |
| uniq | uniq -c count adjacent duplicates (sort first) |
| head, tail | First or last lines, tail -n +2 skips a header |
| xargs | Turn input lines into command arguments |
| jq | Query and transform JSON |

**Pipes and redirection**

- | sends output to the next command
- > overwrites a file, >> appends, 2> redirects errors, 2>&1 joins errors with output
- set -o pipefail makes a pipeline fail if any part fails

## Deep Dive

**The Unix philosophy in practice**

Small tools that do one thing, connected by pipes that stream text. A pipeline like grep | awk | sort | uniq -c | sort -rn | head processes gigabytes with little memory, because each stage handles lines as they flow. This makes shell tools ideal for exploring logs and checking files on servers where installing software is not an option.

**grep in depth**

grep searches with regular expressions. -E enables extended syntax (alternation a|b, + and ?), -F treats the pattern as a fixed string (fast, no regex surprises), -i ignores case, -w matches whole words, -v inverts, -c counts, -l lists files, -n shows line numbers, -o prints only the matching part, -A, -B and -C show context lines. ripgrep (rg) is a faster modern alternative that respects .gitignore. Remember grep exits with code 1 when nothing matches, which stops scripts running with set -e; add || true when no match is acceptable.

**sed in depth**

sed applies editing commands to each line: s/regex/replacement/g substitutes, -n with p prints selected lines, d deletes lines, addresses select lines by number or pattern (/ERROR/d). -E enables extended regex. -i edits files in place; on macOS sed -i requires an argument (sed -i '' ...), a portability trap. Use sed for simple, line-based transformations, not for structured data.

**awk in depth**

awk is a small programming language for columnar text. -F sets the separator, $1..$NF are fields, NR the line number, NF the field count. Patterns select lines (awk -F, '$3 > 100'), actions compute, BEGIN and END blocks run before and after. Associative arrays allow grouping: s[$2] += $3 then print per key in END. awk can do joins of small files using NR==FNR, though at that point DuckDB is more readable.

**sort, uniq, cut and friends**

sort -t, -k3,3n sorts by the third comma-separated column numerically; -u removes duplicates; -h understands sizes like 2G. Sorting is locale-dependent: set LC_ALL=C for byte order and speed. uniq only merges adjacent duplicates, hence sort first. cut extracts columns; paste joins files side by side; comm compares two sorted files (lines only in one, only in the other, in both), excellent for reconciling ID lists. tr translates characters, wc counts.

**When text tools fail**

CSV files with quoted commas or newlines inside fields break cut and awk. JSON needs jq. Very large joins or aggregations are easier and safer in DuckDB, which reads CSV, JSON and Parquet directly with SQL and handles quoting correctly. A good engineer knows both: shell for quick looks, SQL or Python for anything that must be correct and maintained.

**jq for JSON**

jq '.items[] | {id, status}' extracts fields, select(.status == "failed") filters, -r prints raw strings, and -c compact lines. It is the standard tool for API responses and cloud CLI output (aws ... --output json | jq).

**Performance tips**

Filter early (grep before sort), use LC_ALL=C, use grep -F for fixed strings, avoid useless cat, and parallelize with xargs -P or GNU parallel for many files.

**Reconcile two ID lists with comm**

```bash
printf "1\n2\n3\n5\n" > source_ids.txt
printf "1\n2\n4\n5\n" > target_ids.txt
echo "missing in target: $(comm -23 source_ids.txt target_ids.txt | tr '\n' ' ')"
echo "unexpected in target: $(comm -13 source_ids.txt target_ids.txt | tr '\n' ' ')"
```

**Output:** missing in target: 3 / unexpected in target: 4. A quick reconciliation between a source export and a loaded table.

**Where cut breaks and DuckDB does not**

```bash
printf 'id,name,amount\n1,"Silva, Ana",10\n2,Rui,20\n' > people.csv
tail -n +2 people.csv | cut -d, -f3
```

**Output:** Ana" / 20. The third field of the first row is really space, Ana and a quote: the comma inside the quoted name shifts the columns, so cut returns part of a name instead of the amount.

**The same file read correctly**

```sql
COPY (SELECT * FROM (VALUES (1, 'Silva, Ana', 10), (2, 'Rui', 20)) t(id, name, amount)) TO 'people.csv' (HEADER, DELIMITER ',');
SELECT SUM(amount) FROM read_csv('people.csv');
```

**Result:** 30. A real CSV parser handles the quoted comma.

## AWS and GCP

| Need | AWS | GCP |
|---|---|---|
| Search logs at scale | CloudWatch Logs Insights | Logs Explorer, Log Analytics (SQL) |
| Query files in storage | Athena | BigQuery external tables |

## Examples

**Shell: count errors by type (tested in Git Bash)**

```bash
printf "2026-12-01 INFO start\n2026-12-01 ERROR timeout db\n2026-12-01 ERROR timeout api\n2026-12-01 WARN slow\n2026-12-01 ERROR auth api\n" > app.log
grep -c ERROR app.log
grep ERROR app.log | awk '{print $3}' | sort | uniq -c | sort -rn
```

**Output:** 3 / 2 timeout / 1 auth. Three errors, two of them timeouts.

**Shell: sum a CSV column and fix values (tested in Git Bash)**

```bash
printf "id,country,amount\n1,PT,10.5\n2,ES,20\n3,PT,4.5\n" > sales.csv
tail -n +2 sales.csv | awk -F, '{s[$2]+=$3} END {for (c in s) print c, s[c]}' | sort
sed 's/,PT,/,Portugal,/' sales.csv | sed -n '2p'
```

**Output:** ES 20 / PT 15 / 1,Portugal,10.5. awk groups and sums, sed replaces text.

**Python: the same group-by**

```python
import csv, io
from collections import defaultdict

data = "id,country,amount\n1,PT,10.5\n2,ES,20\n3,PT,4.5\n"
totals = defaultdict(float)
for row in csv.DictReader(io.StringIO(data)):
    totals[row["country"]] += float(row["amount"])
print(dict(sorted(totals.items())))
```

**Output:** {'ES': 20.0, 'PT': 15.0}

## Common Pitfalls

- uniq without sort, which only merges adjacent duplicates
- Splitting CSV with commas inside quoted fields using cut or awk
- sed -i without a backup on important files
- Forgetting pipefail, so a failing grep in a pipeline goes unnoticed

## Interview Questions

**1. How would you find the top 10 IP addresses in an access log?**

awk '{print $1}' access.log | sort | uniq -c | sort -rn | head -10

**2. What is the difference between grep, sed and awk?**

grep filters lines, sed transforms text with patterns, awk processes fields and can compute.

**3. When do you stop using shell tools?**

When the data has quoting, nested structure or logic that needs tests: then use Python, DuckDB or jq.

## Interview Answers in Depth

**Find the ten slowest endpoints from an access log where the last field is the duration in ms.**

**Strong answer:** awk '{print $7, $NF}' access.log | sort -k2,2nr | head -10 for single slowest requests, or aggregate with awk '{s[$7]+=$NF; c[$7]++} END {for (k in s) print s[k]/c[k], k}' | sort -rn | head for averages. For anything recurring, load the log into a query engine.

**Follow-up: the log is 30 GB. Still fine?** Yes, streaming tools handle it; filter early and use LC_ALL=C. For repeated analysis, convert to Parquet.

**Why is my uniq -c output wrong?**

**Strong answer:** uniq only merges adjacent lines; sort first.

**When would you not use awk on a CSV?**

**Strong answer:** When fields can contain quoted separators or newlines. Use DuckDB, Python csv or a proper parser.

**Trap:** assuming every CSV is simply comma-split.

## Links

- Bash Scripting
- File Formats: CSV, JSON, Avro, Parquet, ORC
