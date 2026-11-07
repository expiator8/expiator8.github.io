books = {7: "컴퓨팅 첫거름"}
loans = [(member, 7) for member in "ABC"]
views = {m: books[b] for m, b in loans}
receipts = views.copy()
books[7] = "컴퓨팅 첫걸음"
wrong = [m for m, b in loans if views[m] != books[b]]
print(wrong)
for m, b in loans:
    views[m] = books[b]
print(views["A"], receipts["A"])
