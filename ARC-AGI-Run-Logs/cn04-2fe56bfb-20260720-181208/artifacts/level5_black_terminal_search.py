from itertools import combinations, product


SHAPES = {
    "A": {
        "ports": {(2, 0), (0, 1)},
        "body": {(2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)},
        "origin": (15, 1),
    },
    "B": {
        # The black relative cell (1,3) is modeled as a fourth terminal.
        "ports": {(2, 0), (0, 1), (3, 2), (1, 3)},
        "body": {(1, 0), (1, 1), (1, 2), (2, 2)},
        "origin": (7, 4),
    },
    "E": {
        "ports": {(2, 0), (2, 2), (2, 4)},
        "body": {(0, 0), (1, 0), (0, 1), (0, 2), (1, 2), (0, 3), (0, 4), (1, 4)},
        "origin": (1, 12),
    },
    "C": {
        "ports": {(0, 0), (2, 1)},
        "body": {(0, 1), (0, 2), (1, 2), (2, 2)},
        "origin": (15, 15),
    },
}


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def sub(a, b):
    return a[0] - b[0], a[1] - b[1]


def rotations(shape):
    ports = set(shape["ports"])
    body = set(shape["body"])
    result = []
    for turns in range(4):
        all_cells = ports | body
        width = max(x for x, _ in all_cells) + 1
        height = max(y for _, y in all_cells) + 1
        result.append({"turns": turns, "ports": tuple(sorted(ports)), "body": set(body), "width": width, "height": height})
        ports = {(height - 1 - y, x) for x, y in ports}
        body = {(height - 1 - y, x) for x, y in body}
    return result


ROTS = {name: rotations(shape) for name, shape in SHAPES.items()}
NODES = [(name, idx) for name in ("A", "B", "E", "C") for idx in range(len(ROTS[name][0]["ports"]))]


def partitions(nodes):
    if not nodes:
        yield []
        return
    first = nodes[0]
    for size in range(2, 5):
        for indices in combinations(range(1, len(nodes)), size - 1):
            group = [first] + [nodes[idx] for idx in indices]
            if len({name for name, _ in group}) != size:
                continue
            removed = {0, *indices}
            remaining = [node for idx, node in enumerate(nodes) if idx not in removed]
            for rest in partitions(remaining):
                yield [group] + rest


def is_connected(partition):
    reached = {"B"}
    changed = True
    while changed:
        changed = False
        for group in partition:
            names = {name for name, _ in group}
            if names & reached and not names <= reached:
                reached |= names
                changed = True
    return len(reached) == 4


PARTITIONS = [partition for partition in partitions(NODES) if is_connected(partition)]
print("partitions", len(PARTITIONS))


def placed(rot, origin):
    return {
        "ports": {add(origin, point) for point in rot["ports"]},
        "body": {add(origin, point) for point in rot["body"]},
    }


solutions = []
consistent_count = 0
port_valid_count = 0
body_reject_count = 0
seen = set()
for choice_tuple in product(*(ROTS[name] for name in ("A", "B", "E", "C"))):
    choice = dict(zip(("A", "B", "E", "C"), choice_tuple))
    ports = {name: tuple(rot["ports"]) for name, rot in choice.items()}
    for partition in PARTITIONS:
        equations = []
        for group in partition:
            equations.extend((group[0], node) for node in group[1:])
        relative = {"B": (0, 0)}
        while len(relative) < 4:
            progress = False
            for (left, li), (right, ri) in equations:
                if left in relative and right not in relative:
                    relative[right] = add(relative[left], sub(ports[left][li], ports[right][ri]))
                    progress = True
                elif right in relative and left not in relative:
                    relative[left] = add(relative[right], sub(ports[right][ri], ports[left][li]))
                    progress = True
            if not progress:
                break
        if len(relative) < 4:
            continue
        if any(add(relative[l], ports[l][li]) != add(relative[r], ports[r][ri]) for (l, li), (r, ri) in equations):
            continue
        consistent_count += 1
        config = {name: placed(choice[name], relative[name]) for name in choice}
        counts = {}
        for item in config.values():
            for point in item["ports"]:
                counts[point] = counts.get(point, 0) + 1
        if any(count < 2 for count in counts.values()):
            continue
        port_valid_count += 1
        bad = False
        names = list(config)
        for idx, left in enumerate(names):
            for right in names[idx + 1:]:
                if config[left]["body"] & (config[right]["body"] | config[right]["ports"]):
                    bad = True
                if config[right]["body"] & config[left]["ports"]:
                    bad = True
        if bad:
            body_reject_count += 1
            continue
        cells = set().union(*(item["ports"] | item["body"] for item in config.values()))
        min_x, max_x = min(x for x, _ in cells), max(x for x, _ in cells)
        min_y, max_y = min(y for _, y in cells), max(y for _, y in cells)
        if max_x - min_x >= 21 or max_y - min_y >= 21:
            continue
        best = None
        for sx in range(-min_x, 21 - max_x):
            for sy in range(-min_y, 21 - max_y):
                score = sum(rot["turns"] for rot in choice.values())
                for name in choice:
                    final_origin = add(relative[name], (sx, sy))
                    original = SHAPES[name]["origin"]
                    score += abs(final_origin[0] - original[0]) + abs(final_origin[1] - original[1])
                if best is None or score < best[0]:
                    best = score, (sx, sy)
        shift = best[1]
        origins = {name: add(relative[name], shift) for name in choice}
        signature = tuple((name, choice[name]["turns"], origins[name]) for name in ("A", "B", "E", "C"))
        if signature in seen:
            continue
        seen.add(signature)
        absolute = {name: placed(choice[name], origins[name]) for name in choice}
        junctions = {}
        for name, item in absolute.items():
            for point in item["ports"]:
                junctions.setdefault(point, []).append(name)
        solutions.append((best[0], choice, origins, absolute, junctions))

print("consistent", consistent_count, "port_valid", port_valid_count, "body_reject", body_reject_count, "solutions", len(solutions))
solutions.sort(key=lambda item: item[0])
for idx, (score, choice, origins, absolute, junctions) in enumerate(solutions[:40], 1):
    print("\nSOLUTION", idx, "cost", score, "junctions", sorted((p, tuple(sorted(n))) for p, n in junctions.items()))
    for name in ("A", "B", "E", "C"):
        print(name, "turns", choice[name]["turns"], "origin", origins[name], "ports", sorted(absolute[name]["ports"]), "body", sorted(absolute[name]["body"]))
