from collections import Counter
fixed = Counter()
recent = []
tokens, last = 3, 0
for t in [59]*3 + [60]*3 + [80]:
    ok = fixed[t // 60] < 3
    fixed[t // 60] += ok
    recent = [s for s in recent if s > t - 60]
    sliding = len(recent) < 3
    if sliding:
        recent.append(t)
    tokens = min(3, tokens + (t - last) / 20)
    last = t
    bucket = tokens >= 1
    tokens -= bucket
    print(t, int(ok), int(sliding), int(bucket))
