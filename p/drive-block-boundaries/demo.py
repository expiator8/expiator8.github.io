old = b"abc|def|ghi|"
new = b"X" + old

def fixed(b):
    return [b[i:i+4] for i in range(0, len(b), 4)]

def records(b):
    parts = b.split(b"|")
    blocks = [p + b"|" for p in parts[:-1]]
    if parts[-1]:
        blocks.append(parts[-1])
    return blocks

for split in (fixed, records):
    known = set(split(old))
    print(sum(len(p) for p in split(new) if p not in known))
