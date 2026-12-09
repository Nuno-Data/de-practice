# Seeds and Packages: Why a delimiter matters

import hashlib
def key(*parts, sep=""):
    return hashlib.md5(sep.join("_null_" if p is None else str(p) for p in parts).encode()).hexdigest()
print(key("ab", "c") == key("a", "bc"), key("ab", "c", sep="-") == key("a", "bc", sep="-"), key("a", None, sep="-") == key("a", "", sep="-"))

# Output: True False False
