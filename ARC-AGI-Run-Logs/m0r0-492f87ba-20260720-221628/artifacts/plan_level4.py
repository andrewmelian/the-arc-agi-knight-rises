from collections import deque

left_right = {9, 14, 19, 39, 44, 49}
floor_by_y = {
    14: set(left_right),
    19: set(left_right),
    24: set(left_right),
    29: {9, 14, 19, 24, 29, 34, 39, 44, 49},
    34: set(left_right),
    39: set(left_right),
    44: set(left_right),
}
floor = {(x, y) for y, xs in floor_by_y.items() for x in xs}
token_start = ((14, 34), (44, 24))
block_start = (29, 29)

single_actions = {
    "U": (0, -5), "D": (0, 5), "L": (-5, 0), "R": (5, 0)
}
token_actions = {
    "U": ((0, -5), (0, -5)),
    "D": ((0, 5), (0, 5)),
    "O": ((-5, 0), (5, 0)),
    "I": ((5, 0), (-5, 0)),
}


def neighbors(pos):
    for name, (dx, dy) in single_actions.items():
        nxt = (pos[0] + dx, pos[1] + dy)
        if nxt in floor:
            yield name, nxt


def token_plan(block):
    queue = deque([token_start])
    prior = {token_start: None}
    via = {}
    while queue:
        state = queue.popleft()
        for name, (ld, rd) in token_actions.items():
            lraw = (state[0][0] + ld[0], state[0][1] + ld[1])
            rraw = (state[1][0] + rd[0], state[1][1] + rd[1])
            collision = (
                (lraw == rraw and lraw in floor and lraw != block)
                or (lraw == state[1] and rraw == state[0])
            )
            if collision:
                path = [(name + "-COLLIDE", state)]
                cur = state
                while prior[cur] is not None:
                    path.append((via[cur], cur))
                    cur = prior[cur]
                return list(reversed(path))
            nl = lraw if lraw in floor and lraw != block else state[0]
            nr = rraw if rraw in floor and rraw != block else state[1]
            nxt = (nl, nr)
            if nxt == state or nxt in prior:
                continue
            prior[nxt] = state
            via[nxt] = name
            queue.append(nxt)
    return None


queue = deque([block_start])
block_prior = {block_start: None}
block_via = {}
while queue:
    cur = queue.popleft()
    for name, nxt in neighbors(cur):
        if nxt in token_start or nxt in block_prior:
            continue
        block_prior[nxt] = cur
        block_via[nxt] = name
        queue.append(nxt)

best = None
for block, distance in sorted(
    ((cell, 0) for cell in block_prior),
    key=lambda item: 0,
):
    path = token_plan(block)
    if path is None:
        continue
    block_distance = 0
    cur = block
    while block_prior[cur] is not None:
        block_distance += 1
        cur = block_prior[cur]
    total = block_distance + len(path)
    if best is None or total < best[0]:
        best = (total, block_distance, block, path)

if best is None:
    raise SystemExit("no static block solution")

total, block_distance, block_goal, token_path = best
block_path = []
cur = block_goal
while block_prior[cur] is not None:
    block_path.append((block_via[cur], cur))
    cur = block_prior[cur]
block_path.reverse()

print("BEST", "total", total, "block_goal", block_goal, "block_moves", block_distance, "token_moves", len(token_path))
for i, item in enumerate(block_path, 1):
    print("B", i, item)
for i, item in enumerate(token_path, 1):
    print("T", i, item)

