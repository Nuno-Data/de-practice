# Blob Storage and ADLS Gen2: Is it worth moving small files

files, kb, months = 1_000_000, 50, 6
gb = files * kb / 1024 / 1024
saved = gb * (0.018 - 0.010) * months
move = files / 10_000 * 0.10
print(round(gb, 1), round(saved, 2), round(move, 2))

# Output: 47.7 2.29 10.0 with invented prices: moving costs more than it saves. Compact first.
