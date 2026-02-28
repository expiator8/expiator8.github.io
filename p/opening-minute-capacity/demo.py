from math import ceil

peak = 864000 // 10 // 60
for nodes in (6, 8, 9):
    capacity = nodes * 200
    backlog = 0
    for _ in range(60):
        backlog = max(0, backlog + peak - capacity)
    print(nodes, backlog, ceil(backlog / capacity))
