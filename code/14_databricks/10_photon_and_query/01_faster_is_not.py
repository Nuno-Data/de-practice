# Photon and Query Optimization: Faster is not always cheaper

def cost(minutes, dbu_rate, dbu_price, vm_hour):
    return round(minutes / 60 * (dbu_rate * dbu_price + vm_hour), 2)

base = cost(60, 10, 0.15, 4)
print(base, cost(24, 20, 0.15, 4), cost(52, 20, 0.15, 4))

# Output: 5.5 2.8 6.07. Photon at 2.5 times speed saves half, going only from 60 to 52 minutes it costs more. Illustrative prices.
