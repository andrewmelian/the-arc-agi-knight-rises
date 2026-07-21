from collections import deque

xs = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]
ys = [9, 12, 15, 18, 21, 39, 42, 45, 48, 51]

# Observation shows that each orientation is one 20-cycle, not two 10-cycles.
horizontal = [(x, 15) for x in xs] + [(x, 45) for x in xs]
vertical = [(15, y) for y in ys] + [(45, y) for y in ys]
cycles = {"H+": horizontal, "H-": horizontal, "V+": vertical, "V-": vertical}


def move(vertex, action):
    cycle = cycles[action]
    if vertex not in cycle:
        return vertex
    index = cycle.index(vertex)
    delta = 1 if action.endswith("+") else -1
    return cycle[(index + delta) % len(cycle)]


# State after H+ twice, V- once, H- three times.
start = ((45, 12), (51, 15))  # B, C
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
