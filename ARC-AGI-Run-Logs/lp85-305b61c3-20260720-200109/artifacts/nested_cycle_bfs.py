from collections import deque

top = [(17, 6), (23, 6), (29, 6), (35, 6), (41, 6)]
main = [
    (17, 6), (23, 6), (29, 6), (35, 6), (41, 6),
    (17, 54), (23, 54), (29, 54), (29, 48),
    (29, 42), (23, 42), (17, 42), (17, 36),
    (17, 30), (23, 30), (29, 30), (29, 24),
    (29, 18), (23, 18), (17, 18), (17, 12),
]
cycles = {"T+": top, "T-": top, "M+": main, "M-": main}


def move(vertex, action):
    cycle = cycles[action]
    if vertex not in cycle:
        return vertex
    index = cycle.index(vertex)
    delta = 1 if action.endswith("+") else -1
    return cycle[(index + delta) % len(cycle)]


# State after observed T+ once and M+ once.
start = tuple(sorted((main[8], main[20])))
goal = tuple(sorted((main[0], main[4])))
queue = deque([start])
parent = {start: None}
via = {}

while queue:
    state = queue.popleft()
    if state == goal:
        break
    for action in cycles:
        nxt = tuple(sorted(move(vertex, action) for vertex in state))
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
        state = tuple(sorted(move(vertex, action) for vertex in state))
    print(action, count, state)
