from collections import deque

XS = list(range(6, 55, 4))

left_clean = {
    6: set(range(6, 27, 4)),
    10: set(range(6, 27, 4)),
    14: set(range(6, 27, 4)),
    18: {6, 10},
    22: {6, 10, 18},
    26: {6, 10, 14, 18, 22},
    30: {6, 10, 14, 18, 22},
    34: {6, 10, 14, 18, 22},
    38: {18},
    42: set(range(6, 27, 4)),
    46: set(XS),
    50: set(XS),
}
right_clean = {
    6: set(range(34, 55, 4)),
    10: set(range(34, 55, 4)),
    14: set(range(34, 55, 4)),
    18: {50, 54},
    22: {50, 54},
    26: set(range(34, 55, 4)),
    30: set(range(34, 55, 4)),
    34: set(range(34, 55, 4)),
    38: {34},
    42: set(range(34, 55, 4)),
    46: set(XS),
    50: set(XS),
}

left_hazard = {(26, y) for y in (26, 30, 34)}
left_hazard |= {(x, 38) for x in (6, 10, 14, 22, 26)}
right_hazard = {(x, 38) for x in (38, 42, 46, 50, 54)}
for x in XS:
    left_hazard.add((x, 54))
    right_hazard.add((x, 54))

actions = {
    "U": ((0, -4), (0, -4)),
    "D": ((0, 4), (0, 4)),
    "O": ((-4, 0), (4, 0)),
    "I": ((4, 0), (-4, 0)),
}


def advance(pos, delta, clean, hazard):
    x, y = pos
    target = (x + delta[0], y + delta[1])
    if target in hazard:
        return None
    if target[1] in clean and target[0] in clean[target[1]]:
        return target
    return pos


start = ((22, 10), (38, 10))
queue = deque([start])
prior = {start: None}
via = {}
goal = None

while queue:
    state = queue.popleft()
    left, right = state
    if left[1] in (46, 50) and right[1] in (46, 50) and left[1] == right[1]:
        goal = state
        break
    for name, (ld, rd) in actions.items():
        nl = advance(left, ld, left_clean, left_hazard)
        nr = advance(right, rd, right_clean, right_hazard)
        if nl is None or nr is None:
            continue
        nxt = (nl, nr)
        if nxt == state or nxt in prior:
            continue
        prior[nxt] = state
        via[nxt] = name
        queue.append(nxt)

if goal is None:
    print("NO SAFE SYNCHRONIZED LOWER-CHAMBER STATE")
else:
    path = []
    cur = goal
    while prior[cur] is not None:
        path.append((via[cur], cur))
        cur = prior[cur]
    path.reverse()
    print("steps", len(path), "goal", goal)
    for index, (action, state) in enumerate(path, 1):
        print(index, action, state)

