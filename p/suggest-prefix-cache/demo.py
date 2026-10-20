counts = {"도자기": 90, "도서관": 80,
          "도서전": 70, "도서관법": 10}

def top(prefix):
    keys = [k for k in counts if k.startswith(prefix)]
    return sorted(keys, key=lambda k: (-counts[k], k))[:2]

for score in (10, 100):
    counts["도서관법"] = score
    for prefix in ["도", "도서", "도서관"]:
        print(prefix, top(prefix))
