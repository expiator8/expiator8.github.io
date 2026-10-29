from collections import defaultdict

docs = ["로그 관리 입문", "관리 화면에서 로그 읽기", "로그 수집과 관리"]
index = defaultdict(lambda: defaultdict(set))
for n, doc in enumerate(docs, 1):
    for pos, word in enumerate(doc.split()):
        index[word][n].add(pos)

a, b = index["로그"], index["관리"]
both = a.keys() & b.keys()
phrase = [n for n in both if any(
    pos + 1 in b[n] for pos in a[n])]
print(sorted(both), sorted(phrase))
