from heapq import heappush, heappop

def run(aging):
    queue = [(0, 0, "archive")]
    for t in range(10):
        score = 3 - t if aging else 3
        heappush(queue, (-score, t, "preview"))
        if heappop(queue)[2] == "archive":
            return t
    return "waiting"

print(run(False), run(True))
