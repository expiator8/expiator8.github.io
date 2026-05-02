def refill(guard):
    db = (7, 10000)
    pending = db
    db = (8, 8000)
    minimum = db[0]
    cache = None
    if not guard or pending[0] >= minimum:
        cache = pending
    return cache or db

print(refill(False), refill(True))
assert refill(True)[1] == 8000
