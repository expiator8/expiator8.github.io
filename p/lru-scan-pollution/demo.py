from collections import OrderedDict

def run(bypass):
    cache = OrderedDict()
    hits = []
    for k in "ABCABCXYZABC":
        hits.append(k in cache)
        if bypass and k in "XYZ":
            continue
        cache[k] = 1
        cache.move_to_end(k)
        if len(cache) > 3:
            cache.popitem(last=False)
    return sum(hits[-3:]), len(hits) - sum(hits)

print(run(False), run(True))
