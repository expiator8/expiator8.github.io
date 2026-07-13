from itertools import product

pairs = product(["/list", "/item/{id}"],
                [200, 500], ["a", "b", "c"])
requests = (group for group in pairs for _ in range(100))
rows = [(*group, n) for n, group in enumerate(requests)]
for n in (2, 3, 4):
    print(n, len({row[:n] for row in rows}))
