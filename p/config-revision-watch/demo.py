current = (7, 4)
for version, workers in [(9, 2), (8, 8), (10, 0), (11, 3)]:
    newer = version > current[0]
    if newer and 1 <= workers <= 16:
        current = version, workers
    print(current)
assert current == (11, 3)
