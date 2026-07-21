from collections import deque

# Observation-derived level-3 geometry. Shared vertices are identical tuples.
left = [
    (21, 19), (24, 19), (27, 19), (30, 22),
    (33, 25), (33, 28), (33, 31), (30, 34),
    (27, 37), (24, 37), (21, 37), (18, 34),
    (15, 31), (15, 28), (15, 25), (18, 22),
]
right = [
    (33, 19), (36, 19), (39, 19), (42, 22),
    (45, 25), (45, 28), (45, 31), (42, 34),
    (39, 37), (36, 37), (33, 37), (30, 34),
    (27, 31), (27, 28), (27, 25), (30, 22),
]

cycles = {"L+": left, "L-": left, "R+": right, "R-": right}


def move_vertex(vertex, action):
    cycle = cycles[action]
    if vertex not in cycle:
        return vertex
    index = cycle.index(vertex)
    delta = 1 if action.endswith("+") else -1
    return cycle[(index + delta) % len(cycle)]


start = ((42, 22), (18, 34))  # B, C
goal = ((15, 28), (45, 28))
queue = deque([start])
parent = {start: None}
via = {}

while queue:
    state = queue.popleft()
    if state == goal:
        break
    for action in cycles:
        nxt = tuple(move_vertex(v, action) for v in state)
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
        state = tuple(move_vertex(v, action) for v in state)
    print(action, count, state)
