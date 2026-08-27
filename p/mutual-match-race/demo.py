from itertools import permutations
from collections import Counter

def outcomes(first):
    counts = Counter()
    for seq in permutations(["AR", "AW", "BR", "BW"]):
        if any(next(x[1] for x in seq if x[0] == u) != first
               for u in "AB"):
            continue
        hits = sum(seq.index(u+"R") > seq.index(v+"W")
                   for u, v in [("A", "B"), ("B", "A")])
        counts[hits] += 1
    return sorted(counts.items())

print(outcomes("R"))
print(outcomes("W"))
