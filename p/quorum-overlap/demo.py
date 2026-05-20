from itertools import combinations

def misses(w, r):
    writes = list(combinations("ABC", w))
    reads = list(combinations("ABC", r))
    return [(a, b) for a in writes for b in reads
            if set(a).isdisjoint(b)]

for w, r in [(1, 2), (2, 1), (2, 2), (3, 1)]:
    print(w, r, len(misses(w, r)))
