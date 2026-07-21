from itertools import permutations, product


SHAPES = {
    "A": {
        "ports": {(2, 0), (0, 1)},
        "body": {(2, 1), (0, 2), (2, 2), (0, 3), (2, 3), (0, 4), (1, 4), (2, 4)},
        "origin": (15, 1),
    },
    "B": {
        "ports": {(2, 0), (0, 1), (3, 2)},
        # The black cell at relative (1,3) is conservatively collision-bearing body.
        "body": {(1, 0), (1, 1), (1, 2), (2, 2), (1, 3)},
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


def normalize(points):
    min_x = min(x for x, _ in points)
    min_y = min(y for _, y in points)
    return {(x - min_x, y - min_y) for x, y in points}


def rotate_once(points, width, height):
    return {(height - 1 - y, x) for x, y in points}


def rotations(shape):
    ports = set(shape["ports"])
    body = set(shape["body"])
    out = []
    for turns in range(4):
        all_cells = ports | body
        width = max(x for x, _ in all_cells) + 1
        height = max(y for _, y in all_cells) + 1
        out.append({"turns": turns, "ports": tuple(sorted(ports)), "body": set(body), "width": width, "height": height})
        raw_ports = rotate_once(ports, width, height)
        raw_body = rotate_once(body, width, height)
        all_rotated = raw_ports | raw_body
        min_x = min(x for x, _ in all_rotated)
        min_y = min(y for _, y in all_rotated)
        ports = {(x - min_x, y - min_y) for x, y in raw_ports}
        body = {(x - min_x, y - min_y) for x, y in raw_body}
    return out


ROTS = {name: rotations(shape) for name, shape in SHAPES.items()}


def add(p, q):
    return p[0] + q[0], p[1] + q[1]


def sub(p, q):
    return p[0] - q[0], p[1] - q[1]


def placed(rot, origin):
    return {
        "ports": {add(p, origin) for p in rot["ports"]},
        "body": {add(p, origin) for p in rot["body"]},
    }


def valid_board(rot, origin):
    return origin[0] >= 0 and origin[1] >= 0 and origin[0] + rot["width"] <= 21 and origin[1] + rot["height"] <= 21


def collision_free(config):
    names = list(config)
    for i, left in enumerate(names):
        for right in names[i + 1 :]:
            if config[left]["body"] & (config[right]["body"] | config[right]["ports"]):
                return False
            if config[right]["body"] & config[left]["ports"]:
                return False
    port_counts = {}
    for item in config.values():
        for p in item["ports"]:
            port_counts[p] = port_counts.get(p, 0) + 1
    return sorted(port_counts.values()) == [2, 2, 2, 2, 2]


def cost(solution):
    total = 0
    for name, data in solution.items():
        origin = SHAPES[name]["origin"]
        total += data["rot"]["turns"]
        total += abs(data["origin"][0] - origin[0]) + abs(data["origin"][1] - origin[1])
    return total


# B stays fixed in its original orientation. A and C each connect to B and E;
# B and E also connect directly. This is K4 minus the A-C edge.
b_rot = ROTS["B"][0]
b_origin = SHAPES["B"]["origin"]
b_ports = tuple(b_rot["ports"])
solutions = []

for b_assignment_values in permutations(b_ports):
    b_for = dict(zip(("A", "E", "C"), b_assignment_values))
    b_abs = {name: add(port, b_origin) for name, port in b_for.items()}
    for a_rot, e_rot, c_rot in product(ROTS["A"], ROTS["E"], ROTS["C"]):
        for a_values in permutations(a_rot["ports"]):
            a_for = dict(zip(("B", "E"), a_values))
            a_origin = sub(b_abs["A"], a_for["B"])
            if not valid_board(a_rot, a_origin):
                continue
            ae_target = add(a_for["E"], a_origin)
            for e_values in permutations(e_rot["ports"]):
                e_for = dict(zip(("A", "B", "C"), e_values))
                e_origin = sub(b_abs["E"], e_for["B"])
                if not valid_board(e_rot, e_origin) or add(e_for["A"], e_origin) != ae_target:
                    continue
                ec_target = add(e_for["C"], e_origin)
                for c_values in permutations(c_rot["ports"]):
                    c_for = dict(zip(("B", "E"), c_values))
                    c_origin = sub(b_abs["C"], c_for["B"])
                    if not valid_board(c_rot, c_origin) or add(c_for["E"], c_origin) != ec_target:
                        continue
                    raw = {
                        "A": {"rot": a_rot, "origin": a_origin},
                        "B": {"rot": b_rot, "origin": b_origin},
                        "E": {"rot": e_rot, "origin": e_origin},
                        "C": {"rot": c_rot, "origin": c_origin},
                    }
                    config = {name: placed(data["rot"], data["origin"]) for name, data in raw.items()}
                    if collision_free(config):
                        raw["edges"] = {
                            "AB": b_abs["A"],
                            "BE": b_abs["E"],
                            "BC": b_abs["C"],
                            "AE": ae_target,
                            "EC": ec_target,
                        }
                        raw["cost"] = cost(raw)
                        solutions.append(raw)

solutions.sort(key=lambda item: (item["cost"], tuple(item["edges"].values())))
print(f"solutions={len(solutions)}")
for idx, solution in enumerate(solutions[:30], 1):
    print(f"\n#{idx} cost={solution['cost']} edges={solution['edges']}")
    for name in ("A", "B", "E", "C"):
        data = solution[name]
        absolute = placed(data["rot"], data["origin"])
        print(
            name,
            "turns", data["rot"]["turns"],
            "origin", data["origin"],
            "ports", sorted(absolute["ports"]),
            "body", sorted(absolute["body"]),
        )


def make_matchings(nodes):
    if not nodes:
        yield []
        return
    first = nodes[0]
    for idx in range(1, len(nodes)):
        other = nodes[idx]
        if first[0] == other[0]:
            continue
        remaining = nodes[1:idx] + nodes[idx + 1 :]
        for rest in make_matchings(remaining):
            yield [(first, other)] + rest


PORT_NODES = []
for component in ("A", "B", "E", "C"):
    PORT_NODES.extend((component, idx) for idx in range(len(ROTS[component][0]["ports"])))


def connected_matching(matching):
    reached = {"B"}
    changed = True
    while changed:
        changed = False
        for (left, _), (right, _) in matching:
            if left in reached and right not in reached:
                reached.add(right)
                changed = True
            if right in reached and left not in reached:
                reached.add(left)
                changed = True
    return len(reached) == 4


MATCHINGS = [matching for matching in make_matchings(PORT_NODES) if connected_matching(matching)]
print(f"connected_cross_component_matchings={len(MATCHINGS)}")

generic_solutions = []
seen = set()
consistent_layouts = 0
paired_port_layouts = 0
body_collision_layouts = 0
for rotations_choice in product(*(ROTS[name] for name in ("A", "B", "E", "C"))):
    chosen = dict(zip(("A", "B", "E", "C"), rotations_choice))
    ports = {name: tuple(rot["ports"]) for name, rot in chosen.items()}
    for matching in MATCHINGS:
        relative = {"B": (0, 0)}
        consistent = True
        while len(relative) < 4:
            progress = False
            for (left, left_idx), (right, right_idx) in matching:
                left_port = ports[left][left_idx]
                right_port = ports[right][right_idx]
                if left in relative and right not in relative:
                    relative[right] = add(relative[left], sub(left_port, right_port))
                    progress = True
                elif right in relative and left not in relative:
                    relative[left] = add(relative[right], sub(right_port, left_port))
                    progress = True
            if not progress:
                consistent = False
                break
        if not consistent:
            continue
        for (left, left_idx), (right, right_idx) in matching:
            if add(relative[left], ports[left][left_idx]) != add(relative[right], ports[right][right_idx]):
                consistent = False
                break
        if not consistent:
            continue
        consistent_layouts += 1
        relative_config = {name: placed(chosen[name], relative[name]) for name in chosen}
        port_counts = {}
        for item in relative_config.values():
            for point in item["ports"]:
                port_counts[point] = port_counts.get(point, 0) + 1
        if sorted(port_counts.values()) != [2, 2, 2, 2, 2]:
            continue
        paired_port_layouts += 1
        if not collision_free(relative_config):
            body_collision_layouts += 1
            continue
        all_cells = set()
        for item in relative_config.values():
            all_cells |= item["ports"] | item["body"]
        min_x = min(x for x, _ in all_cells)
        max_x = max(x for x, _ in all_cells)
        min_y = min(y for _, y in all_cells)
        max_y = max(y for _, y in all_cells)
        best_shift = None
        best_cost = None
        for shift_x in range(-min_x, 21 - max_x):
            for shift_y in range(-min_y, 21 - max_y):
                candidate_cost = sum(rot["turns"] for rot in chosen.values())
                for name in chosen:
                    absolute_origin = add(relative[name], (shift_x, shift_y))
                    original_origin = SHAPES[name]["origin"]
                    candidate_cost += abs(absolute_origin[0] - original_origin[0])
                    candidate_cost += abs(absolute_origin[1] - original_origin[1])
                if best_cost is None or candidate_cost < best_cost:
                    best_cost = candidate_cost
                    best_shift = (shift_x, shift_y)
        origins = {name: add(relative[name], best_shift) for name in chosen}
        signature = tuple((name, chosen[name]["turns"], origins[name]) for name in ("A", "B", "E", "C"))
        if signature in seen:
            continue
        seen.add(signature)
        absolute_config = {name: placed(chosen[name], origins[name]) for name in chosen}
        edge_locations = []
        for (left, left_idx), (right, right_idx) in matching:
            edge_locations.append((left + right, add(origins[left], ports[left][left_idx])))
        generic_solutions.append({
            "cost": best_cost,
            "rotations": chosen,
            "origins": origins,
            "config": absolute_config,
            "edges": sorted(edge_locations),
        })

generic_solutions.sort(key=lambda item: (item["cost"], tuple(item["origins"].values())))
print(
    f"consistent_layouts={consistent_layouts} paired_port_layouts={paired_port_layouts} "
    f"rejected_for_body_collision={body_collision_layouts}"
)
print(f"generic_connected_solutions={len(generic_solutions)}")
for idx, solution in enumerate(generic_solutions[:40], 1):
    print(f"\nGENERIC #{idx} cost={solution['cost']} edges={solution['edges']}")
    for name in ("A", "B", "E", "C"):
        print(
            name,
            "turns", solution["rotations"][name]["turns"],
            "origin", solution["origins"][name],
            "ports", sorted(solution["config"][name]["ports"]),
            "body", sorted(solution["config"][name]["body"]),
        )


from itertools import combinations


def make_port_partitions(nodes):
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
            for rest in make_port_partitions(remaining):
                yield [group] + rest


def connected_partition(partition):
    reached = {"B"}
    changed = True
    while changed:
        changed = False
        for group in partition:
            names = {name for name, _ in group}
            if reached & names and not names <= reached:
                reached |= names
                changed = True
    return len(reached) == 4


PARTITIONS = [partition for partition in make_port_partitions(PORT_NODES) if connected_partition(partition)]
print(f"connected_port_partitions={len(PARTITIONS)}")

hyper_solutions = []
hyper_seen = set()
hyper_consistent = 0
hyper_port_valid = 0
hyper_body_rejected = 0
for rotations_choice in product(*(ROTS[name] for name in ("A", "B", "E", "C"))):
    chosen = dict(zip(("A", "B", "E", "C"), rotations_choice))
    ports = {name: tuple(rot["ports"]) for name, rot in chosen.items()}
    for partition in PARTITIONS:
        equations = []
        for group in partition:
            left = group[0]
            for right in group[1:]:
                equations.append((left, right))
        relative = {"B": (0, 0)}
        consistent = True
        while len(relative) < 4:
            progress = False
            for (left, left_idx), (right, right_idx) in equations:
                left_port = ports[left][left_idx]
                right_port = ports[right][right_idx]
                if left in relative and right not in relative:
                    relative[right] = add(relative[left], sub(left_port, right_port))
                    progress = True
                elif right in relative and left not in relative:
                    relative[left] = add(relative[right], sub(right_port, left_port))
                    progress = True
            if not progress:
                consistent = False
                break
        if not consistent:
            continue
        for (left, left_idx), (right, right_idx) in equations:
            if add(relative[left], ports[left][left_idx]) != add(relative[right], ports[right][right_idx]):
                consistent = False
                break
        if not consistent:
            continue
        hyper_consistent += 1
        relative_config = {name: placed(chosen[name], relative[name]) for name in chosen}
        port_counts = {}
        for item in relative_config.values():
            for point in item["ports"]:
                port_counts[point] = port_counts.get(point, 0) + 1
        if any(count < 2 for count in port_counts.values()):
            continue
        hyper_port_valid += 1
        body_bad = False
        names = list(relative_config)
        for i, left in enumerate(names):
            for right in names[i + 1 :]:
                if relative_config[left]["body"] & (relative_config[right]["body"] | relative_config[right]["ports"]):
                    body_bad = True
                if relative_config[right]["body"] & relative_config[left]["ports"]:
                    body_bad = True
        if body_bad:
            hyper_body_rejected += 1
            continue
        all_cells = set()
        for item in relative_config.values():
            all_cells |= item["ports"] | item["body"]
        min_x = min(x for x, _ in all_cells)
        max_x = max(x for x, _ in all_cells)
        min_y = min(y for _, y in all_cells)
        max_y = max(y for _, y in all_cells)
        best_shift = None
        best_cost = None
        for shift_x in range(-min_x, 21 - max_x):
            for shift_y in range(-min_y, 21 - max_y):
                candidate_cost = sum(rot["turns"] for rot in chosen.values())
                for name in chosen:
                    absolute_origin = add(relative[name], (shift_x, shift_y))
                    original_origin = SHAPES[name]["origin"]
                    candidate_cost += abs(absolute_origin[0] - original_origin[0])
                    candidate_cost += abs(absolute_origin[1] - original_origin[1])
                if best_cost is None or candidate_cost < best_cost:
                    best_cost = candidate_cost
                    best_shift = (shift_x, shift_y)
        origins = {name: add(relative[name], best_shift) for name in chosen}
        signature = tuple((name, chosen[name]["turns"], origins[name]) for name in ("A", "B", "E", "C"))
        if signature in hyper_seen:
            continue
        hyper_seen.add(signature)
        absolute_config = {name: placed(chosen[name], origins[name]) for name in chosen}
        final_counts = {}
        for name, item in absolute_config.items():
            for point in item["ports"]:
                final_counts.setdefault(point, []).append(name)
        hyper_solutions.append({
            "cost": best_cost,
            "rotations": chosen,
            "origins": origins,
            "config": absolute_config,
            "junctions": sorted((point, tuple(sorted(names))) for point, names in final_counts.items()),
        })

hyper_solutions.sort(key=lambda item: (item["cost"], tuple(item["origins"].values())))
print(
    f"hyper_consistent={hyper_consistent} hyper_port_valid={hyper_port_valid} "
    f"hyper_body_rejected={hyper_body_rejected}"
)
print(f"hyper_solutions={len(hyper_solutions)}")
for idx, solution in enumerate(hyper_solutions[:40], 1):
    print(f"\nHYPER #{idx} cost={solution['cost']} junctions={solution['junctions']}")
    for name in ("A", "B", "E", "C"):
        print(
            name,
            "turns", solution["rotations"][name]["turns"],
            "origin", solution["origins"][name],
            "ports", sorted(solution["config"][name]["ports"]),
            "body", sorted(solution["config"][name]["body"]),
        )
