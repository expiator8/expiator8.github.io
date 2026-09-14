rows = [("A", 1, 30, 40), ("B", 1, 50, 60),
        ("B", 2, 95, 97), ("A", 2, 90, 130)]

def board(now):
    scores = {"A": {}, "B": {}}
    for name, task, sent, done in rows * 2:
        if sent < 100 and done <= now:
            d = scores[name]
            d[task] = min(sent, d.get(task, sent))
    return sorted((-len(d), max(d.values()), user)
                  for user, d in scores.items() if d)

for t in (100, 130):
    print(t, [r[2] for r in board(t)])
