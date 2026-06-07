def make(t, worker, seq):
    return (t << 4) | (worker << 2) | (seq & 3)

batch = [make(10, 1, s) for s in range(5)]
print(batch, len(set(batch)))
clock = [10, 11, 10]
ids = [make(t, 1, 0) for t in clock]
print(ids)
assert ids[0] == ids[-1]
