samples = [(10, 1, 1000), (9, 9, 20),
           (8, 8, 20), (0, 0, 0)]
streak = 0
for i, (lines, failed, total) in enumerate(samples, 1):
    bad = total > 0 and failed / total >= .2
    streak = streak + 1 if bad else 0
    print(i, lines >= 10, bad, streak >= 2)
