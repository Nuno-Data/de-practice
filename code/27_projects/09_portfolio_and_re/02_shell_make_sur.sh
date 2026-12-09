# Portfolio and README Checklist: Shell: make sure no secrets or large files are committed

git init -q repo && cd repo
printf 'API_KEY=placeholder\n' > .env
printf '.env\n*.duckdb\n' > .gitignore
head -c 3000000 /dev/zero > big.parquet
git add -A && git commit -qm "Initial commit"
git ls-files
git ls-files -z | xargs -0 du -k | awk '$1 > 1024 {print "large file:", $2}'

# Output: .gitignore and big.parquet are tracked, .env is not, and the check prints "large file: big.parquet". Data files belong in object storage or a download script, not in Git.
