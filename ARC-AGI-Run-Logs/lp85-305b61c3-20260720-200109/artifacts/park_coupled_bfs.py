from collections import deque

# Upper token positions: r0..r7 on row, plus vertical parking cells v1/v2.
# Lower token positions: l0..l3 on its row/square cycle.
start = ("r6", 1)
goal = ("r7", 1)
actions = ("G+", "G-", "U")


def step(state, action):
    upper, lower = state
    if action.startswith("G"):
        delta = 1 if action == "G+" else -1
        if upper.startswith("r"):
            upper = f"r{(int(upper[1:]) + delta) % 8}"
        lower = (lower + delta) % 4
    elif action == "U":
        upper = {"r0": "v2", "v2": "v1", "v1": "r0"}.get(upper, upper)
    return upper, lower


queue = deque([start])
parent = {start: None}
via = {}
while queue:
    state = queue.popleft()
    if state == goal:
        break
    for action in actions:
        nxt = step(state, action)
        if nxt not in parent:
            parent[nxt] = state
            via[nxt] = action
            queue.append(nxt)

path = []
state = goal
while parent[state] is not None:
    path.append(via[state])
    state = parent[state]
path.reverse()
print("moves", len(path), path)
state = start
for action in path:
    state = step(state, action)
    print(action, state)
