tasks = [("e7", "push", "buyer"),
         ("e7", "mail", "buyer"),
         ("e7", "push", "friend")]
replayed = tasks * 2
for size in (1, 2, 3):
    keys = {r[:size] for r in replayed}
    print(size, len(keys))
assert set(replayed) == set(tasks)
