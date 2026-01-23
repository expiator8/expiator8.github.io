levels = ["DEBUG", "INFO",
          "WARN", "ERROR"]

def emitted(logger, sink):
    a = levels.index(logger)
    b = levels.index(sink)
    floor = max(a, b)
    return levels[floor:]

for pair in [("DEBUG", "DEBUG"),
             ("INFO", "WARN"),
             ("DEBUG", "WARN")]:
    print(*emitted(*pair))
kept = emitted("INFO", "DEBUG")
assert kept == levels[1:]
