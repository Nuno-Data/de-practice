# Auditing and Compliance: Unusually large exports

from statistics import median

exports = {"ana": [200, 180, 220], "rui": [150, 170, 50000]}
print({u: v[-1] for u, v in exports.items() if v[-1] > 10 * median(v[:-1])})

# Output: {'rui': 50000}. Rows exported today compared with the usual amount.
