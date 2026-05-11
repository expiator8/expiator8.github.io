from bisect import bisect_left

def owner(k, slots):
    points = sorted(slots)
    i = bisect_left(points, k) % len(points)
    return slots[points[i]]

old = {3: "A", 7: "B", 11: "C"}
new = {**old, 1: "D"}
keys = range(12)
print([k for k in keys if k % 3 != k % 4])
print([k for k in keys if owner(k, old) != owner(k, new)])
