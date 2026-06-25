samples = [(70, 40), (115, 40), (120, 65)]
for a, b in samples:
    both = min(a, b) - 5
    only_a = a - 5
    print(both, both >= 60, only_a >= 60)
