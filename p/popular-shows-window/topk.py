"""Compare minute winners with exact totals for a two-minute window."""
from collections import Counter, defaultdict

# Times in seconds after 10:00. Tuple = event ID, show, event time, arrival time.
rows = []
for show, times in {"A": [1, 2, 3, 4, 5], "B": [61, 62, 63, 64, 65],
                    "C": [6, 7, 8, 9, 66, 67, 68, 69]}.items():
    for t in times:
        rows.append((str(t), show, t, t if t < 68 else 125))
rows.extend([("1", "A", 1, 12), ("1", "A", 1, 14), ("120", "B", 120, 120)])


def aggregate(as_of):
    seen = set()
    buckets = defaultdict(Counter)
    for event_id, show, event_time, arrived in sorted(rows, key=lambda r: r[3]):
        if arrived > as_of or not 0 <= event_time < 120 or event_id in seen:
            continue
        seen.add(event_id)
        buckets[event_time // 60][show] += 1
    return buckets[0], buckets[1]


def rank(counts):
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))


if __name__ == "__main__":
    for cutoff in (120, 125):
        first, second = aggregate(cutoff)
        print(cutoff, rank(first), rank(second), rank(first + second))
        assert rank(first + second) == [("C", 6 if cutoff == 120 else 8), ("A", 5), ("B", 5)]
    assert {rank(first)[0][0], rank(second)[0][0]} == {"A", "B"}
    assert rank(first + second)[0] == ("C", 8)
    assert sum((first + second).values()) == 18
