from math import prod
alphabet = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"
space = len(alphabet) ** 4

def encode(n):
    assert 0 <= n < space
    out = ""
    for _ in range(4):
        n, r = divmod(n, 62)
        out = alphabet[r] + out
    return out

print(encode(0), encode(62), encode(space - 1))
unique = prod(1 - i / space for i in range(10000))
print(round(1 - unique, 4))
