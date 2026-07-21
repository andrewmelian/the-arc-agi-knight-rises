from collections import deque

LEFT = {10, 14, 18, 22, 26}
RIGHT = {34, 38, 42, 46, 50}

base_floor = set()
for y in (10, 14, 18, 22, 26, 34, 38, 42, 46, 50):
    base_floor |= {(x, y) for x in LEFT | RIGHT}
base_floor.add((30, 42))

keys = {
    (18, 14): "C",
    (42, 14): "E",
    (18, 42): "E",
}
doors = {
    "E": {(14, 30), (18, 30), (22, 30)},
    "C": {(38, 30), (42, 30), (46, 30)},
}

token_actions = {
    "U": ((0, -4), (0, -4)),
    "D": ((0, 4), (0, 4)),
    # Level 6 restores the original mapping.
    "I": ((4, 0), (-4, 0)),
    "O": ((-4, 0), (4, 0)),
}
block_actions = {
    "U": (0, -4),
    "D": (0, 4),
    "L": (-4, 0),
    "R": (4, 0),
}

pattern_by_y = {
    6: {6, 10, 14, 18, 22, 26, 30, 34, 38, 42, 46, 50, 54},
    10: {6, 30, 54},
    14: {6, 30, 54},
    18: {6, 30, 54},
    22: {6, 30, 54},
    26: {6, 30, 54},
    30: {6, 10, 26, 30, 34, 50, 54},
    34: {6, 30, 54},
    38: {6, 30, 54},
    42: {6, 54},
    46: {6, 30, 54},
    50: {6, 30, 54},
    54: {6, 10, 14, 18, 22, 26, 30, 34, 38, 42, 46, 50, 54},
}
pattern = {(x, y) for y, xs in pattern_by_y.items() for x in xs}


def active_colors(left, right):
    return {keys[pos] for pos in (left, right) if pos in keys}


def traversable(pos, active):
    if pos in base_floor or pos in keys:
        return True
    return any(color in active and pos in cells for color, cells in doors.items())


# State: left token, right token, block, focus ('T' paired tokens or 'B' block).
start = ((18, 22), (42, 22), (30, 42), "T")
queue = deque([start])
prior = {start: None}
via = {}
goal = None
goal_action = None

while queue:
    state = queue.popleft()
    left, right, block, focus = state
    active = active_colors(left, right)

    # A coordinate click switches focus; the click itself is one controller step.
    switched = (left, right, block, "B" if focus == "T" else "T")
    if switched not in prior:
        prior[switched] = state
        via[switched] = "CLICK_BLOCK" if focus == "T" else "CLICK_TOKENS"
        queue.append(switched)

    if focus == "T":
        for name, (ld, rd) in token_actions.items():
            lraw = (left[0] + ld[0], left[1] + ld[1])
            rraw = (right[0] + rd[0], right[1] + rd[1])
            if lraw in pattern or rraw in pattern:
                continue
            collision = (
                (lraw == rraw and traversable(lraw, active) and lraw != block)
                or (lraw == right and rraw == left)
            )
            if collision:
                goal = state
                goal_action = "T" + name
                queue.clear()
                break
            nl = lraw if traversable(lraw, active) and lraw != block else left
            nr = rraw if traversable(rraw, active) and rraw != block else right
            nxt = (nl, nr, block, focus)
            if nxt == state or nxt in prior:
                continue
            prior[nxt] = state
            via[nxt] = "T" + name
            queue.append(nxt)
    else:
        for name, (dx, dy) in block_actions.items():
            raw = (block[0] + dx, block[1] + dy)
            if raw in pattern:
                continue
            nb = raw if traversable(raw, active) and raw not in (left, right) else block
            nxt = (left, right, nb, focus)
            if nxt == state or nxt in prior:
                continue
            prior[nxt] = state
            via[nxt] = "B" + name
            queue.append(nxt)

if goal is None:
    raise SystemExit("no combined pressure/block collision route")

path = [(goal_action + "-COLLIDE", goal)]
cur = goal
while prior[cur] is not None:
    path.append((via[cur], cur))
    cur = prior[cur]
path.reverse()
print("steps", len(path), "goal_state", goal)
for i, item in enumerate(path, 1):
    print(i, item)
