# Permissions and Users: umask for a shared team directory

for umask in (0o022, 0o002, 0o077):
    print(oct(umask), oct(0o666 & ~umask), oct(0o777 & ~umask))

# Output: 0o22 0o644 0o755 / 0o2 0o664 0o775 / 0o77 0o600 0o700. umask 002 makes new files group writable for team directories, 077 keeps them private.
