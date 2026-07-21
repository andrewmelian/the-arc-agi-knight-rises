from itertools import product


SHAPES = {
    "A": {
        "ports": {(2, 0), (0, 1)},
        "body": {(2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)},
        "origin": (15, 1),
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

# Fully grown B after four ACTION5 inputs. Coordinates are relative to its fixed top-left.
B = {
    "ports": {(2, 0), (0, 1), (3, 2), (0, 3), (5, 4), (0, 5), (4, 6)},
    "body": {
        (1, 0), (1, 1), (1, 2), (2, 2),
        (1, 3),
        (1, 4), (2, 4), (3, 4), (4, 4),
        (1, 5),
        (1, 6), (2, 6), (3, 6),
    },
    "origin": (7, 4),
}


def rotate(points, width, height):
    return {(height - 1 - y, x) for x, y in points}


def rotations(shape):
    ports = set(shape["ports"])
    body = set(shape["body"])
    result = []
    for turns in range(4):
        all_cells = ports | body
        width = max(x for x, _ in all_cells) + 1
        height = max(y for _, y in all_cells) + 1
        result.append({"turns": turns, "ports": set(ports), "body": set(body), "width": width, "height": height})
        ports = rotate(ports, width, height)
        body = rotate(body, width, height)
    return result


ROTS = {name: rotations(shape) for name, shape in SHAPES.items()}


def add(left, right):
    return left[0] + right[0], left[1] + right[1]


def sub(left, right):
    return left[0] - right[0], left[1] - right[1]


def place(rot, origin):
    return {
        "ports": {add(point, origin) for point in rot["ports"]},
        "body": {add(point, origin) for point in rot["body"]},
    }


# Keep B at relative origin (0,0); enumerate every rotation+translation of each external
# piece whose complete port set lies on a subset of B's seven ports.
candidates = {}
for name in ("A", "E", "C"):
    seen = set()
    options = []
    for rot in ROTS[name]:
        for own_port in rot["ports"]:
            for target in B["ports"]:
                origin = sub(target, own_port)
                absolute = place(rot, origin)
                if not absolute["ports"] <= B["ports"]:
                    continue
                signature = (rot["turns"], origin)
                if signature in seen:
                    continue
                seen.add(signature)
                options.append({"rot": rot, "origin": origin, **absolute})
    candidates[name] = options
    print(name, "candidates", len(options))


solutions = []
for a, e, c in product(candidates["A"], candidates["E"], candidates["C"]):
    port_sets = [a["ports"], e["ports"], c["ports"]]
    if set().union(*port_sets) != B["ports"]:
        continue
    if sum(len(points) for points in port_sets) != len(B["ports"]):
        continue
    bodies = {"B": B["body"], "A": a["body"], "E": e["body"], "C": c["body"]}
    bad = False
    names = list(bodies)
    for idx, left in enumerate(names):
        for right in names[idx + 1:]:
            if bodies[left] & bodies[right]:
                bad = True
    if bad:
        continue
    relative = {"B": (0, 0), "A": a["origin"], "E": e["origin"], "C": c["origin"]}
    configs = {"B": {"ports": B["ports"], "body": B["body"]}, "A": a, "E": e, "C": c}
    all_cells = set().union(*(item["ports"] | item["body"] for item in configs.values()))
    min_x = min(x for x, _ in all_cells)
    max_x = max(x for x, _ in all_cells)
    min_y = min(y for _, y in all_cells)
    max_y = max(y for _, y in all_cells)
    if max_x - min_x >= 21 or max_y - min_y >= 21:
        continue
    best = None
    for sx in range(-min_x, 21 - max_x):
        for sy in range(-min_y, 21 - max_y):
            shift = (sx, sy)
            origins = {name: add(origin, shift) for name, origin in relative.items()}
            # Four growth actions plus external rotations and all translations.
            score = 4 + a["rot"]["turns"] + e["rot"]["turns"] + c["rot"]["turns"]
            originals = {"B": B["origin"], **{name: SHAPES[name]["origin"] for name in SHAPES}}
            for name in origins:
                score += abs(origins[name][0] - originals[name][0]) + abs(origins[name][1] - originals[name][1])
            if best is None or score < best[0]:
                best = score, shift, origins
    solutions.append({"score": best[0], "shift": best[1], "origins": best[2], "a": a, "e": e, "c": c})


solutions.sort(key=lambda item: item["score"])
print("solutions", len(solutions))
for idx, solution in enumerate(solutions[:40], 1):
    print("\nSOLUTION", idx, "score", solution["score"], "B_origin", solution["origins"]["B"])
    shift = solution["shift"]
    for name in ("B", "A", "E", "C"):
        if name == "B":
            turns = "grow4"
            rel_ports = B["ports"]
            rel_body = B["body"]
        else:
            option = solution[name.lower()]
            turns = option["rot"]["turns"]
            rel_ports = option["ports"]
            rel_body = option["body"]
        print(
            name,
            "turns", turns,
            "origin", solution["origins"][name],
            "ports", sorted(add(point, shift) for point in rel_ports),
            "body", sorted(add(point, shift) for point in rel_body),
        )
