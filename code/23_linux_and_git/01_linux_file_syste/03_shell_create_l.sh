# Linux File System and Navigation: Shell: create, list and measure (tested in Git Bash)

mkdir -p lake/raw/2026-12-01 lake/curated
printf "id,amount\n1,10\n2,20\n" > lake/raw/2026-12-01/orders.csv
printf "id,amount\n3,30\n" > lake/raw/2026-12-01/orders_late.csv
find lake -name "*.csv" | sort
cat lake/raw/2026-12-01/*.csv | wc -l

# Output: lake/raw/2026-12-01/orders.csv / lake/raw/2026-12-01/orders_late.csv / 5. Two files, five lines including two headers.
