"""Replay synthetic seat-map messages. No network or server is needed."""
from itertools import permutations


def recover(revisions):
    # Revision is contiguous within this show. Each delta changes one seat.
    current, seats = 40, {"A12": "free", "B07": "held"}
    changes = {41: ("A12", "held"), 42: ("B07", "free"), 43: ("A12", "sold")}
    latest = 43, {"A12": "sold", "B07": "free"}
    trace = []

    def refresh():
        # The server reads the whole map and its cursor in the same snapshot.
        nonlocal current, seats
        current, seats = latest[0], latest[1].copy()

    for version in revisions:
        if version <= current:
            trace.append("ignore")
        elif version == current + 1:
            seat, state = changes[version]
            seats[seat] = state
            current = version
            trace.append("apply")
        else:
            refresh()
            trace.append("snapshot")
    if current < latest[0]:  # An independent heartbeat reports the server cursor.
        refresh()
        trace.append("heartbeat-refresh")
    assert (current, seats) == latest
    return trace


if __name__ == "__main__":
    for sequence in [(41, 41, 43, 42), (41, 42), (41, 42, 43)]:
        print(sequence, recover(sequence))
    cases = [seq for length in range(4) for seq in permutations((41, 42, 43), length)]
    for seq in cases:
        recover(seq)
    print(len(cases), "ordered subsets converged")
