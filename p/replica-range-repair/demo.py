from hashlib import sha256

def tree(data):
    if len(data) == 1:
        return (sha256(data).digest(),)
    m = len(data) // 2
    a, b = tree(data[:m]), tree(data[m:])
    return sha256(a[0] + b[0]).digest(), a, b

def compare(a, b):
    if a[0] == b[0]:
        return 1, 0
    if len(a) == 1:
        return 1, 1
    x, y = compare(a[1], b[1])
    u, v = compare(a[2], b[2])
    return 1 + x + u, y + v

for other in [b"abcdefgh", b"abcdeXgh", b"12345678"]:
    print(compare(tree(b"abcdefgh"), tree(other)))
