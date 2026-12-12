"""Read a fabricated booking trace. No external logging service required."""
from collections import Counter

# Seconds after 10:00, instance, request, hold, event, outcome, level.
rows = [
    (0, "api-1", "r1", "H1", "hold", "created", "INFO"),
    (299, "api-2", "r2", "H1", "confirm", "timeout", "WARN"),
    (300, "api-1", "r3", "H2", "hold", "created", "INFO"),
    (301, "worker-1", "r4", "H1", "confirm", "stale_hold", "WARN"),
    (302, "worker-2", "r5", "H2", "confirm", "sold", "INFO"),
    (305, "api-2", "r6", "H1", "reconcile", "pending", "ERROR"),
    (312, "api-1", "r7", "H1", "reconcile", "pending", "ERROR"),
]
fields = ("t", "instance", "request_id", "hold_id", "event", "outcome", "level")
logs = [dict(zip(fields, row), show_id=7, seat="A12") for row in rows]


def lookup(**where):
    return sorted((r for r in logs if all(r[k] == v for k, v in where.items())),
                  key=lambda r: r["t"])


def pending_counts(records):
    # Both pending records belong to one event-time minute in this fixture.
    return Counter(r["hold_id"] for r in records
                   if r["level"] == "ERROR" and r["event"] == "reconcile"
                   and r["outcome"] == "pending")


if __name__ == "__main__":
    attempts = lookup(request_id="r2")
    history = lookup(hold_id="H1")
    timeline = lookup(show_id=7, seat="A12")
    assert [len(attempts), len(history), len(timeline)] == [1, 5, 7]
    assert not lookup(hold_id="H1", outcome="sold")
    assert [r["hold_id"] for r in lookup(outcome="sold")] == ["H2"]
    print("request / hold / seat:", len(attempts), len(history), len(timeline))
    for row in timeline:
        print(row["t"], row["instance"], row["hold_id"], row["outcome"])
    errors = pending_counts(timeline)
    assert errors == {"H1": 2}
    assert pending_counts(timeline * 2) == {"H1": 4}
    print("pending rows:", sum(errors.values()), "distinct holds:", len(errors))
