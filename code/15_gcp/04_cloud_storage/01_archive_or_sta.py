# Cloud Storage: Archive or Standard?

def monthly(tb, store, retrieve, reads_per_month):
    return round(tb * 1000 * (store + retrieve * reads_per_month), 2)

for reads in (0, 1):
    print(reads, monthly(1, 0.020, 0.0, reads), monthly(1, 0.0012, 0.05, reads))

# Output: 0 20.0 1.2, then 1 20.0 51.2. Illustrative prices: archive wins only if it is not read.
