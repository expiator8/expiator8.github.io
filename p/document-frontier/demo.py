def simulate(split):
    jobs = "A1 A2 A3 B1 C1".split()
    now, ready, result = 0, {}, []
    while jobs:
        def start(j):
            return max(now, ready.get(j[0], 0))
        job = min(jobs, key=start) if split else jobs[0]
        now = start(job)
        jobs.remove(job)
        result.append((job, now))
        ready[job[0]] = now + 3
        now += 1
    return result

print(simulate(False))
print(simulate(True))
