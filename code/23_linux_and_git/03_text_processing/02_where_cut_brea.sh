# Text Processing: grep, sed, awk: Where cut breaks and DuckDB does not

printf 'id,name,amount\n1,"Silva, Ana",10\n2,Rui,20\n' > people.csv
tail -n +2 people.csv | cut -d, -f3

# Output: Ana" / 20. The third field of the first row is really space, Ana and a quote: the comma inside the quoted name shifts the columns, so cut returns part of a name instead of the amount.
