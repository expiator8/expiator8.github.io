rows = [(host, "g1", line)
        for host in "AB" for line in (1, 2)]
rows.append(rows[1])
print(len(rows))
print(len({r[2] for r in rows}))
print(len(set(rows)))
assert len(set(rows + [("A", "g2", 1)])) == 5
