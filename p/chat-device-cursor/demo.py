saved = {101, 102, 103}
cursor = 103
for seq in [105, 105, 104]:
    saved.add(seq)
    while cursor + 1 in saved:
        cursor += 1
    print(seq, cursor, len(saved))
assert cursor == 105 and len(saved) == 5
