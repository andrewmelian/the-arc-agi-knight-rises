from collections import deque
from itertools import combinations, permutations

floor_by_y = {
    10: {14, 34, 38, 42, 46, 50},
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
floor = {(x, y) for y, xs in floor_by_y.items() for x in xs}
deltas = {"U": (0, -4), "D": (0, 4), "L": (-4, 0), "R": (4, 0)}
token_deltas = {
    "U": ((0, -4), (0, -4)),
    "D": ((0, 4), (0, 4)),
    "O": ((-4, 0), (4, 0)),
    "I": ((4, 0), (-4, 0)),
}


def neighbors(pos):
    for name, (dx, dy) in deltas.items():
        nxt = (pos[0] + dx, pos[1] + dy)
        if nxt in floor:
            yield name, nxt


unseen = set(floor)
components = []
while unseen:
    seed = next(iter(unseen))
    comp = {seed}
    queue = deque([seed])
    unseen.remove(seed)
    while queue:
        cur = queue.popleft()
        for _, nxt in neighbors(cur):
            if nxt in unseen:
                unseen.remove(nxt)
                comp.add(nxt)
                queue.append(nxt)
    components.append(comp)
components.sort(key=lambda c: min(c))
print("components", [(len(c), min(c), max(c)) for c in components])

token_start = ((22, 42), (42, 30))
block_start = ((14, 10), (34, 10), (50, 10))


def reachable_for_block(start, fixed_tokens):
    seen = {start}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for _, nxt in neighbors(cur):
            if nxt in fixed_tokens or nxt in seen:
                continue
            seen.add(nxt)
            queue.append(nxt)
    return seen


block_domains = [sorted(reachable_for_block(b, set(token_start))) for b in block_start]
print("block_domains", [len(d) for d in block_domains])


def token_plan(blocks):
    queue = deque([token_start])
    prior = {token_start: None}
    via = {}
    blocked = set(blocks)
    while queue:
        state = queue.popleft()
        for name, (ld, rd) in token_deltas.items():
            lraw = (state[0][0] + ld[0], state[0][1] + ld[1])
            rraw = (state[1][0] + rd[0], state[1][1] + rd[1])
            valid_collision = (
                (lraw == rraw and lraw in floor and lraw not in blocked)
                or (lraw == state[1] and rraw == state[0])
            )
            if valid_collision:
                path = [(name + "-COLLIDE", state)]
                cur = state
                while prior[cur] is not None:
                    path.append((via[cur], cur))
                    cur = prior[cur]
                return list(reversed(path))
            nl = lraw if lraw in floor and lraw not in blocked else state[0]
            nr = rraw if rraw in floor and rraw not in blocked else state[1]
            nxt = (nl, nr)
            if nxt == state or nxt in prior:
                continue
            prior[nxt] = state
            via[nxt] = name
            queue.append(nxt)
    return None


def distance_map(start):
    dist = {start: 0}
    queue = deque([start])
    while queue:
        cur = queue.popleft()
        for _, nxt in neighbors(cur):
            if nxt in token_start or nxt in dist:
                continue
            dist[nxt] = dist[cur] + 1
            queue.append(nxt)
    return dist


dists = [distance_map(start) for start in block_start]
candidates = []
common_domain = sorted(set.intersection(*(set(d) for d in block_domains)))
for combo in combinations(common_domain, 3):
    cost = min(
        sum(dists[i].get(targets[i], 10**6) for i in range(3))
        for targets in permutations(combo)
    )
    if cost < 10**6:
        candidates.append((cost, combo))
candidates.sort()

chosen = None
best_total = 10**6
for checked, (block_cost, blocks) in enumerate(candidates, 1):
    if block_cost < 29:
        continue
    if block_cost > 29:
        break
    plan = token_plan(blocks)
    if plan and block_cost + len(plan) < best_total:
        best_total = block_cost + len(plan)
        chosen = (block_cost, blocks, plan, checked)

if chosen is None:
    print("NO_STATIC", len(candidates))
    raise SystemExit

block_cost, chosen_blocks, plan, checked = chosen
print("BEST_STATIC", chosen_blocks, "block_cost", block_cost, "checked", checked, "token_steps", len(plan))

start_blocks = tuple(sorted(block_start))
goal_blocks = tuple(sorted(chosen_blocks))
queue = deque([start_blocks])
prior_blocks = {start_blocks: None}
via_blocks = {}
while queue:
    state = queue.popleft()
    if state == goal_blocks:
        break
    occupied = set(state)
    for old in state:
        for action, nxt in neighbors(old):
            if nxt in token_start or nxt in occupied:
                continue
            new_state = tuple(sorted((occupied - {old}) | {nxt}))
            if new_state in prior_blocks:
                continue
            prior_blocks[new_state] = state
            via_blocks[new_state] = (old, action, nxt)
            queue.append(new_state)
else:
    raise SystemExit("chosen static configuration not jointly reachable")

block_path = []
cur = goal_blocks
while prior_blocks[cur] is not None:
    block_path.append((via_blocks[cur], cur))
    cur = prior_blocks[cur]
block_path.reverse()
print("BLOCK_MOVES", len(block_path))
for i, item in enumerate(block_path, 1):
    print("B", i, item)
print("TOKEN_MOVES", len(plan))
for i, item in enumerate(plan, 1):
    print("T", i, item)
