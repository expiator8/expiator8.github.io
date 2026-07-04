holds = {}
spent = 0

def reserve(key, amount):
    if key in holds or amount > 100 - spent - sum(holds.values()):
        return False
    holds[key] = amount
    return True

print(reserve("a", 70), reserve("b", 60))
for key, cost in [("a", 45), ("a", 45)]:
    if key in holds:
        limit = holds.pop(key)
        assert 0 <= cost <= limit
        spent += cost
print(spent, reserve("c", 50), sum(holds.values()))
