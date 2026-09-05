from math import dist
p = (99, 50)
cars = {"A": (60, 50), "B": (101, 50), "C": (190, 50)}

def nearby(rings):
    def fits(q):
        return all(abs(a // 100 - b // 100) <= rings
                   for a, b in zip(p, q))
    return sorted((dist(p, q), name) for name, q in cars.items()
                  if fits(q) and dist(p, q) <= 50)

print(nearby(0))
print(nearby(1))
