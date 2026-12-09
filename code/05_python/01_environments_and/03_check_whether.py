# Environments and Package Management: Check whether a package is installed

from importlib.metadata import PackageNotFoundError, version

for name in ["pip", "package-that-does-not-exist"]:
    try:
        print(name, bool(version(name)))
    except PackageNotFoundError:
        print(name, False)

# Output: pip True, then False for the missing package
