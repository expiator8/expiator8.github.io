def lookup(expiry, now):
    if expiry is None:
        return 404, "missing"
    if now >= expiry:
        return 404, "expired"
    return 302, "redirect"

for expiry in [None, 720, 780]:
    print(*lookup(expiry, 720))
assert lookup(720, 719)[0] == 302
assert lookup(720, 720)[0] == 404
