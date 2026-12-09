# Event Hubs: Egress decides the units

from math import ceil

mb_in, events_in, groups = 4, 3000, 3
need = [ceil(mb_in), ceil(events_in / 1000), ceil(mb_in * groups / 2)]
print(need, max(need))

# Output: [4, 3, 6] 6. Reading by three groups needs more than writing.
