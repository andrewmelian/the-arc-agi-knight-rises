from collections import deque

xs = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]
ys = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]
horizontal = [[(x, y) for x in xs] for y in (15, 45)]
vertical = [[(x, y) for y in ys] for x in (15, 45)]


def move(vertex, action):
    family = horizontal if action.startswith("H") else vertical
    delta = 1 if action.endswith("+") else -1
    for cycle in family:
        if vertex in cycle:
            index = cycle.index(vertex)
            return cycle[(index + delta) % len(cycle)]
    return vertex


# State after observed H+ twice and V- once.
start = ((45, 12), (15, 45))  # B, C
goal = ((45, 45), (51, 45))
actions = ("H+", "H-", "V+", "V-")
queue = deque([start])
parent = {start: None}
via = {}

while queue:
    state = queue.popleft()
    if state == goal:
        break
    for action in actions:
        nxt = tuple(move(vertex, action) for vertex in state)
        if len(set(nxt)) != 2 or nxt in parent:
            continue
        parent[nxt] = state
        via[nxt] = action
        queue.append(nxt)

if goal not in parent:
    raise SystemExit("no solution")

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
