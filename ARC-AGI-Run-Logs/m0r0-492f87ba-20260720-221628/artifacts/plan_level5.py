from collections import deque

XS_ALL = set(range(2, 59, 4))
LEFT = set(range(2, 27, 4))
RIGHT = set(range(34, 59, 4))

base_floor = set()
for y in (10, 14, 18):
    base_floor |= {(x, y) for x in XS_ALL}
base_floor |= {(x, 6) for x in XS_ALL if x != 14}
base_floor |= {(x, 26) for x in LEFT}
base_floor |= {(x, 26) for x in (38, 42, 46, 50, 54)}
base_floor |= {(x, 30) for x in LEFT | {38, 42, 46, 50, 54}}
base_floor |= {(x, 34) for x in LEFT | RIGHT}
base_floor |= {(x, 42) for x in LEFT | RIGHT}
base_floor |= {(x, 46) for x in ({2, 6, 10, 18, 22, 26} | RIGHT)}
base_floor |= {(x, 50) for x in ({2, 6, 10, 18, 22, 26} | RIGHT)}
base_floor |= {(x, 54) for x in LEFT | RIGHT}

keys = {
    (14, 6): "F",
    (14, 50): "F",
    (34, 26): "E",
    (58, 26): "C",
}
doors = {
    "E": {(14, 22), (18, 22), (22, 22)},
    "F": {(42, 22), (46, 22), (50, 22), (42, 38), (46, 38), (50, 38)},
    "C": {(10, 38), (14, 38), (18, 38)},
}

actions = {
    "U": ((0, -4), (0, -4)),
    "D": ((0, 4), (0, 4)),
    # Level 5 reverses the earlier horizontal mapping.
    "I": ((4, 0), (-4, 0)),
    "O": ((-4, 0), (4, 0)),
}


def active_colors(left, right):
    return {keys[pos] for pos in (left, right) if pos in keys}


def traversable(pos, active):
    if pos in base_floor or pos in keys:
        return True
    return any(color in active and pos in cells for color, cells in doors.items())


start = ((22, 42), (38, 26))
queue = deque([start])
prior = {start: None}
via = {}
goal = None
goal_action = None

while queue:
    state = queue.popleft()
    left, right = state
    active = active_colors(left, right)
    for name, (ld, rd) in actions.items():
        lraw = (left[0] + ld[0], left[1] + ld[1])
        rraw = (right[0] + rd[0], right[1] + rd[1])
        collision = (
            (lraw == rraw and traversable(lraw, active))
            or (lraw == right and rraw == left)
        )
        if collision:
            goal = state
            goal_action = name
            queue.clear()
            break
        nl = lraw if traversable(lraw, active) else left
        nr = rraw if traversable(rraw, active) else right
        nxt = (nl, nr)
        if nxt == state or nxt in prior:
            continue
        prior[nxt] = state
        via[nxt] = name
        queue.append(nxt)

if goal is None:
    raise SystemExit("no key/door collision route")

path = [(goal_action + "-COLLIDE", goal)]
cur = goal
while prior[cur] is not None:
    path.append((via[cur], cur))
    cur = prior[cur]
path.reverse()
print("steps", len(path), "goal_state", goal)
for i, item in enumerate(path, 1):
    print(i, item)
