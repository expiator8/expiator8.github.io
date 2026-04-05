def page(price, stock, extra):
    if max(price, stock) > 270:
        return 300, "unavailable"
    elapsed = max(price, stock, min(extra, 150))
    return elapsed + 30, "full" if extra <= 150 else "basic"

print(page(90, 120, 420))
print(page(90, 310, 30))
print(page(90, 120, 100))
