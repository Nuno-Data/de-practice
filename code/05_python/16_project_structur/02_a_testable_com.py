# Project Structure and Packaging: A testable command-line entry point

import argparse

def main(arguments=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=True)
    parser.add_argument("--dry-run", action="store_true")
    options = parser.parse_args(arguments)
    print(options.date, options.dry_run)
    return 0

if __name__ == "__main__":
    raise SystemExit(main(["--date", "2026-01-01", "--dry-run"]))

# Output: 2026-01-01 True. Real commands would call main() without fixed arguments.
