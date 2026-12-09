# Cheat Sheets: Shell: a classic text pipeline

printf 'id,country\n1,PT\n2,DE\n3,PT\n4,FR\n5,PT\n' > users.csv
tail -n +2 users.csv | cut -d, -f2 | sort | uniq -c | sort -rn | head -2

# Output: 3 PT, then 1 FR (counts are right-aligned by uniq). Skip the header, take column 2, count each value and show the top two.
