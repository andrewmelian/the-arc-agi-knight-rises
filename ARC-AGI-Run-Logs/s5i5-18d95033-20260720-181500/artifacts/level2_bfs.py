from collections import deque

# Observation-derived prismatic-chain model for level 2.
# State = extension counts (c, a, b, e), each action changes one by 1.

OBSTACLES = [
    (33, 56, 9, 11),   # F top bar
    (33, 35, 12, 26),  # F left leg
    (42, 44, 15, 44),  # F right leg
]

GOAL_PIXELS = {(52, 30), (51, 31), (52, 31), (53, 31), (52, 32)}


def overlaps(r1, r2):
    x1, x2, y1, y2 = r1
    a1, a2, b1, b2 = r2
    return not (x2 < a1 or a2 < x1 or y2 < b1 or b2 < y1)


def parts(state):
    c, a, b, e = state
    return {
        "C": (10, 11 + 3*c, 39, 41),
        "A": (12 + 3*c, 14 + 3*c, 39 - 3*a, 40),
        "B": (13 + 3*c, 14 + 3*c + 3*b, 36 - 3*a, 38 - 3*a),
        "E": (15 + 3*(c+b), 17 + 3*(c+b), 37 - 3*a, 38 - 3*a + 3*e),
    }


def head(state):
    c, a, b, e = state
    return 16 + 3*(c+b), 37 - 3*a + 3*e


def safe(state):
    if min(state) < 0 or max(state) > 16:
        return False
    for rect in parts(state).values():
        x1, x2, y1, y2 = rect
        if x1 < 0 or x2 > 63 or y1 < 0 or y2 > 53:
            return False
        if any(overlaps(rect, obs) for obs in OBSTACLES):
            return False
    return True


def is_goal(state):
    return head(state) in GOAL_PIXELS


START = (8, 3, 0, 0)
MOVES = [
    ("C+", 0, 1), ("C-", 0, -1),
    ("A+", 1, 1), ("A-", 1, -1),
    ("B+", 2, 1), ("B-", 2, -1),
    ("E+", 3, 1), ("E-", 3, -1),
]

queue = deque([START])
parent = {START: None}
via = {}
goal = None

while queue:
    state = queue.popleft()
    if is_goal(state):
        goal = state
        break
    for name, idx, delta in MOVES:
        nxt = list(state)
        nxt[idx] += delta
        nxt = tuple(nxt)
        if nxt not in parent and safe(nxt):
            parent[nxt] = state
            via[nxt] = name
            queue.append(nxt)

if goal is None:
    print("NO PATH")
else:
    path = []
    cur = goal
    while parent[cur] is not None:
        path.append((via[cur], cur, head(cur)))
        cur = parent[cur]
    path.reverse()
    print("START", START, "head", head(START), "safe", safe(START))
    print("GOAL", goal, "head", head(goal), "steps", len(path))
    for item in path:
        print(item)
