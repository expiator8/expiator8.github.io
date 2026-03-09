jobs = [9, 1, 9, 1, 9, 1]
for cyclic in (True, False):
    loads = [0, 0]
    for i, work in enumerate(jobs):
        node = i % 2 if cyclic else loads.index(min(loads))
        loads[node] += work
    print(loads, "finish", max(loads))
