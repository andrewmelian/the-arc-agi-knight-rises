from collections import deque

clean_by_y = {
    10: {38, 42, 46},
    14: {10, 14, 18, 26, 30, 34, 50},
    18: {10, 18, 26, 42, 50},
    22: {10, 18, 26, 34, 38, 42, 46, 50},
    26: {10, 18, 22, 26, 34},
    30: {10, 34, 38, 42, 46, 50},
    34: {6, 10, 14, 18, 22, 26, 46, 50},
    38: {26, 34, 38, 46},
    42: {14, 18, 22, 26, 34, 38, 42, 46, 50},
    46: {14, 18, 22, 26, 34, 38, 42, 46, 50},
    50: {14, 18, 22, 26, 34, 38, 42, 46, 50},
}
special = {(14, 10), (34, 10), (50, 10)}

actions = {
    "U": ((0, -4), (0, -4)),
    "D": ((0, 4), (0, 4)),
    "O": ((-4, 0), (4, 0)),
    "I": ((4, 0), (-4, 0)),
}


def advance(pos, delta):
    target = (pos[0] + delta[0], pos[1] + delta[1])
    if target in special:
        return pos
    if target[1] in clean_by_y and target[0] in clean_by_y[target[1]]:
        return target
    return pos


start = ((22, 42), (42, 30))
queue = deque([start])
prior = {start: None}
via = {}
goal = None
goal_kind = None
goal_action = None

while queue:
    state = queue.popleft()
    for name, (ld, rd) in actions.items():
        lraw = (state[0][0] + ld[0], state[0][1] + ld[1])
        rraw = (state[1][0] + rd[0], state[1][1] + rd[1])
        same_valid_target = (
            lraw == rraw
            and (
                lraw in special
                or (lraw[1] in clean_by_y and lraw[0] in clean_by_y[lraw[1]])
            )
        )
        swap_target = lraw == state[1] and rraw == state[0]
        if same_valid_target or swap_target:
            goal = state
            goal_kind = "same-valid-target" if same_valid_target else "swap-target"
            goal_action = name
            queue.clear()
            break
        nl = advance(state[0], ld)
        nr = advance(state[1], rd)
        if nl is None or nr is None:
            continue
        nxt = (nl, nr)
        if nxt == state or nxt in prior:
            continue
        prior[nxt] = state
        via[nxt] = name
        queue.append(nxt)

if goal is None:
    print("NO REACHABLE VALID COLLISION")
else:
    path = []
    cur = goal
    while prior[cur] is not None:
        path.append((via[cur], cur))
        cur = prior[cur]
    path.reverse()
    path.append((f"{goal_action}-COLLIDE", goal))
    print("steps", len(path), "goal_state", goal, "kind", goal_kind)
    for index, item in enumerate(path, 1):
        print(index, item)
