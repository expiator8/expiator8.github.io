rows = [("A", -4, 4), ("B", 1, 2), ("C", 30, 125)]

def window(column):
    return [r[0] for r in sorted(rows, key=lambda r: r[column])
            if 0 <= r[column] < 60]

print("event", window(1))
print("ingest", window(2))
assert set(window(1)) ^ set(window(2)) == {"A", "C"}
