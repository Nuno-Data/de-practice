# Project Template: Shell: create the skeleton

mkdir -p demo/src/ingest demo/dbt demo/tests demo/orchestration demo/infra demo/.github/workflows
cd demo
printf '.env\n__pycache__/\n*.duckdb\n.terraform/\n*.tfstate*\n' > .gitignore
printf 'API_URL=\nWAREHOUSE_PATH=\n' > .env.example
git init -q && git add -A && git commit -qm "Project skeleton"
find . -path ./.git -prune -o -type d -print | sort | tail -n +2 | tr '\n' ' '; echo
git ls-files

# Output: ./.github ./.github/workflows ./dbt ./infra ./orchestration ./src ./src/ingest ./tests, then .env.example and .gitignore. Git does not track empty folders: they appear in the repository once they contain files.
