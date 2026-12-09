# dbt Core vs dbt Cloud: Break-even by seats

def yearly(seats, seat_month=100, fte=0.10, salary=80_000, infra=1_500):
    return seats * seat_month * 12, round(fte * salary + infra)

for seats in (3, 10, 40):
    managed, own = yearly(seats)
    print(seats, managed, own, "managed" if managed < own else "own")

# Output: 3 3600 9500 managed, then 10 12000 9500 own, then 40 48000 9500 own. Own cost also grows with more people in reality.
