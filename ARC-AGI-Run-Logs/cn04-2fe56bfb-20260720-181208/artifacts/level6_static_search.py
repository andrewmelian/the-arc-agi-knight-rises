from collections import Counter

W = H = 20

# Coordinates are normalized (x, y) coarse cells reconstructed from the live frame.
pieces = {
    "E": {
        "ports": {(4, 2), (2, 4), (0, 5)},
        "body": {(0, 0), (1, 0), (2, 0), (3, 0), (4, 0),
                 (0, 1), (4, 1), (0, 2), (0, 3), (0, 4), (1, 4)},
        "z": set(),
        "origin": (1, 1),
    },
    "C": {
        "ports": {(0, 2), (2, 3)},
        "body": {(0, 0), (1, 0), (2, 0), (3, 0),
                 (0, 1), (3, 1), (3, 2), (3, 3)},
        "z": set(),
        "origin": (15, 1),
    },
    "B": {
        # Fully grown live geometry (growth stage 5, API step 207).
        "ports": {(2, 0), (5, 0), (7, 1), (0, 2), (1, 5), (6, 5)},
        "body": {(1, 1), (2, 1), (1, 2), (1, 3),
                 (6, 0), (6, 1), (6, 2), (6, 3),
                 (1, 4), (2, 4), (3, 4), (4, 4), (5, 4), (6, 4)},
        "z": set(),
        "origin": (6, 6),
    },
    "A": {
        "ports": {(0, 0), (1, 5)},
        "body": {(0, 1), (0, 2), (0, 3), (0, 4), (0, 5)},
        "z": set(),
        "origin": (1, 12),
    },
    "F": {
        # Fully grown live geometry (growth stage 3, API step 226).
        "ports": {(2, 0), (7, 0), (0, 3)},
        "body": {(2, 1), (7, 1), (1, 2), (2, 2), (7, 2), (8, 2),
                 (1, 3), (8, 3),
                 (1, 4), (2, 4), (3, 4), (4, 4),
                 (5, 4), (6, 4), (7, 4), (8, 4)},
        "z": set(),
        "origin": (1, 7),
    },
}


def rotate_cells(cells, width, height):
    return {(height - 1 - y, x) for x, y in cells}


def variants(piece):
    ports, body, z = piece["ports"], piece["body"], piece["z"]
    width = max(x for cells in (ports, body, z) for x, _ in cells) + 1
    height = max(y for cells in (ports, body, z) for _, y in cells) + 1
    out = []
    for turns in range(4):
        out.append((turns, ports, body, z, width, height))
        ports = rotate_cells(ports, width, height)
        body = rotate_cells(body, width, height)
        z = rotate_cells(z, width, height)
        width, height = height, width
    return out


variants_by_name = {name: variants(piece) for name, piece in pieces.items()}


def shifted(cells, origin):
    ox, oy = origin
    return {(x + ox, y + oy) for x, y in cells}


def recurse(placements, port_counts, occupied_bodies, include_z_as_body, solutions, seen_states):
    state_key = tuple(sorted((name, data["turns"], data["origin"]) for name, data in placements.items()))
    if state_key in seen_states:
        return
    seen_states.add(state_key)
    if len(placements) == len(pieces):
        if port_counts and all(count == 2 for count in port_counts.values()):
            all_cells = set()
            for data in placements.values():
                all_cells |= data["ports"] | data["body"] | data["z"]
            min_x = min(x for x, _ in all_cells)
            max_x = max(x for x, _ in all_cells)
            min_y = min(y for _, y in all_cells)
            max_y = max(y for _, y in all_cells)
            if max_x - min_x < W and max_y - min_y < H:
                solutions.append((placements.copy(), (min_x, min_y, max_x, max_y)))
        return

    open_ports = [location for location, count in port_counts.items() if count == 1]
    if not open_ports:
        return
    remaining_port_count = sum(
        len(pieces[name]["ports"]) for name in pieces if name not in placements
    )
    if len(open_ports) > remaining_port_count:
        return

    for name in pieces:
        if name in placements:
            continue
        for turns, ports0, body0, z0, width, height in variants_by_name[name]:
            tried_origins = set()
            for target in open_ports:
                for port in ports0:
                    origin = (target[0] - port[0], target[1] - port[1])
                    if origin in tried_origins:
                        continue
                    tried_origins.add(origin)
                    ports = shifted(ports0, origin)
                    body = shifted(body0, origin)
                    z = shifted(z0, origin)
                    new_counts = port_counts.copy()
                    illegal = False
                    for location in ports:
                        new_counts[location] += 1
                        if new_counts[location] > 2:
                            illegal = True
                            break
                    if illegal:
                        continue
                    effective_body = body | z if include_z_as_body else body
                    if effective_body & occupied_bodies:
                        continue
                    next_open_count = sum(count == 1 for count in new_counts.values())
                    ports_after_this = remaining_port_count - len(pieces[name]["ports"])
                    if next_open_count > ports_after_this:
                        continue
                    placements[name] = {
                        "turns": turns,
                        "origin": origin,
                        "ports": ports,
                        "body": body,
                        "z": z,
                    }
                    recurse(
                        placements,
                        new_counts,
                        occupied_bodies | effective_body,
                        include_z_as_body,
                        solutions,
                        seen_states,
                    )
                    del placements[name]


def score_and_shift(placements, bounds):
    min_x, min_y, max_x, max_y = bounds
    best = None
    for dx in range(-min_x, W - max_x):
        for dy in range(-min_y, H - max_y):
            score = 0
            for name, data in placements.items():
                target = (data["origin"][0] + dx, data["origin"][1] + dy)
                current = pieces[name]["origin"]
                score += data["turns"] + abs(target[0] - current[0]) + abs(target[1] - current[1])
            candidate = (score, dx, dy)
            if best is None or candidate < best:
                best = candidate
    return best


for include_z in (False, True):
    solutions = []
    # Anchor the highest-degree fully grown B hub; global translation is restored later.
    for turns, ports, body, z, width, height in variants_by_name["B"]:
        seen_states = set()
        placement = {
            "turns": turns,
            "origin": (0, 0),
            "ports": ports,
            "body": body,
            "z": z,
        }
        recurse(
            {"B": placement},
            Counter(ports),
            body | z if include_z else body,
            include_z,
            solutions,
            seen_states,
        )
    unique = {}
    for placements, bounds in solutions:
        key = tuple(sorted((name, data["turns"], data["origin"]) for name, data in placements.items()))
        unique[key] = (placements, bounds)
    ranked = sorted((score_and_shift(p, b), p, b) for p, b in unique.values())
    print("include_z_as_body", include_z, "solutions", len(ranked))
    for (score, dx, dy), placements, bounds in ranked[:10]:
        print("score", score, "shift", (dx, dy))
        for name in sorted(placements):
            data = placements[name]
            print(" ", name, "turns", data["turns"],
                  "origin", (data["origin"][0] + dx, data["origin"][1] + dy),
                  "ports", sorted((x + dx, y + dy) for x, y in data["ports"]))
