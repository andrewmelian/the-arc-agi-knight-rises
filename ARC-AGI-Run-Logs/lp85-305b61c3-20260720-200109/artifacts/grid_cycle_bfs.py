from collections import deque

xs = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]
ys = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]
cycles = {
    "HT+": [(x, 15) for x in xs],
    "HT-": [(x, 15) for x in xs],
    "HB+": [(x, 45) for x in xs],
    "HB-": [(x, 45) for x in xs],
    "VL+": [(15, y) for y in ys],
    "VL-": [(15, y) for y in ys],
    "VR+": [(45, y) for y in ys],
    "VR-": [(45, y) for y in ys],
}


def move(vertex, action):
    cycle = cycles[action]
    if vertex not in cycle:
        return vertex
    index = cycle.index(vertex)
    delta = 1 if action.endswith("+") else -1
    return cycle[(index + delta) % len(cycle)]


# State after the first observed HT+ input.
start = ((42, 15), (15, 48))  # B, C
goal = ((45, 45), (51, 45))
queue = deque([start])
parent = {start: None}
via = {}

while queue:
    state = queue.popleft()
    if state == goal:
        break
    for action in cycles:
        nxt = tuple(move(vertex, action) for vertex in state)
        if len(set(nxt)) != 2 or nxt in parent:
            continue
        parent[nxt] = state
        via[nxt] = action
        queue.append(nxt)

path = []
state = goal
while parent[state] is not None:
    path.append(via[state])
    state = parent[state]
path.reverse()

groups = []
for action in path:
    if groups and groups[-1][0] == action:
        groups[-1] = (action, groups[-1][1] + 1)
    else:
        groups.append((action, 1))

print("moves", len(path))
print("groups", groups)
state = start
for action, count in groups:
    for _ in range(count):
        state = tuple(move(vertex, action) for vertex in state)
    print(action, count, state)
