expires = {"A": 300, "B": 120}

def image(t, new_key=False):
    region = "A" if t < 60 else "B"
    old = not new_key and t < expires[region]
    return region, "v1" if old else "v2"

for t in [20, 70, 121]:
    print(t, image(t), image(t, True))
