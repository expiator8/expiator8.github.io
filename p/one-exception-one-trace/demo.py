def run(everywhere):
    records = []

    def call(depth):
        try:
            if depth == 0:
                raise TimeoutError("read")
            call(depth - 1)
        except TimeoutError:
            if everywhere or depth == 2:
                records.append(depth)
            raise

    try:
        call(2)
    except TimeoutError:
        return records

print(run(True), run(False))
assert run(False) == [2]
