pieces = {
    "A": {
        "ports": {(7, 8), (2, 10)},
        "p1": (7, 8),
        "p2": (2, 10),
        "body": {
            (2, 3), (3, 3), (4, 3), (5, 3), (6, 3), (7, 3),
            (2, 4), (7, 4),
            (2, 5), (4, 5), (5, 5), (7, 5),
            (2, 6), (4, 6), (7, 6),
            (2, 7), (4, 7), (5, 7), (6, 7), (7, 7),
            (2, 8), (4, 8),
            (2, 9),
        },
    },
    "E": {
        "ports": {(11, 6), (15, 6)},
        "p1": (11, 6),
        "p2": (15, 6),
        "body": {
            (12, 6), (14, 6),
            (12, 7), (14, 7),
            (12, 8), (14, 8),
            (12, 9), (13, 9), (14, 9),
        },
    },
    "B": {
        "ports": {(5, 15), (7, 15)},
        "p1": (5, 15),
        "p2": (7, 15),
        "body": {(6, 15)},
    },
    "C": {
        "ports": {(14, 13), (14, 18)},
        "p1": (14, 13),
        "p2": (14, 18),
        "body": {
            (15, 13), (16, 13), (17, 13),
            (15, 14), (17, 14),
            (15, 15), (17, 15),
            (15, 16), (17, 16),
            (15, 17), (17, 17),
            (15, 18), (16, 18), (17, 18),
        },
    },
}


def rotate_point(point, turns):
    x, y = point
    for _ in range(turns):
        x, y = -y, x
    return x, y


def place(piece, turns, final_p1):
    origin = piece["p1"]

    def transform(point):
        rel = point[0] - origin[0], point[1] - origin[1]
        rel = rotate_point(rel, turns)
        return final_p1[0] + rel[0], final_p1[1] + rel[1]

    return {
        "ports": {transform(p) for p in piece["ports"]},
        "body": {transform(p) for p in piece["body"]},
    }


placements = {
    "A": place(pieces["A"], 0, (7, 8)),
    "E": place(pieces["E"], 3, (2, 10)),
    "B": place(pieces["B"], 1, (2, 6)),
    "C": place(pieces["C"], 3, (2, 8)),
}

for name, placed in placements.items():
    xs = [x for x, _ in placed["ports"] | placed["body"]]
    ys = [y for _, y in placed["ports"] | placed["body"]]
    print(name, "ports", sorted(placed["ports"]), "bbox", (min(xs), min(ys), max(xs), max(ys)))

for left_index, left_name in enumerate(placements):
    for right_name in list(placements)[left_index + 1:]:
        left = placements[left_name]
        right = placements[right_name]
        print(
            left_name + "/" + right_name,
            "port-port", sorted(left["ports"] & right["ports"]),
            "body-body", sorted(left["body"] & right["body"]),
            "body-port", sorted((left["body"] & right["ports"]) | (right["body"] & left["ports"])),
        )


from collections import Counter
from itertools import permutations, product


def place_from_incoming(piece, turns, incoming_is_p2, target):
    incoming = piece["p2"] if incoming_is_p2 else piece["p1"]
    outgoing = piece["p1"] if incoming_is_p2 else piece["p2"]

    def transform(point):
        rel = point[0] - incoming[0], point[1] - incoming[1]
        rel = rotate_point(rel, turns)
        return target[0] + rel[0], target[1] + rel[1]

    return {
        "ports": {transform(p) for p in piece["ports"]},
        "body": {transform(p) for p in piece["body"]},
        "outgoing": transform(outgoing),
    }


solutions = []
for tail in permutations(("E", "B", "C")):
    order = ("A",) + tail
    for turns in product(range(4), repeat=4):
        for reversed_flags in product((False, True), repeat=4):
            cursor = (0, 0)
            trial = {}
            for name, turn, reversed_flag in zip(order, turns, reversed_flags):
                trial[name] = place_from_incoming(pieces[name], turn, reversed_flag, cursor)
                cursor = trial[name]["outgoing"]
            if cursor != (0, 0):
                continue

            body_counts = Counter(point for placed in trial.values() for point in placed["body"])
            port_counts = Counter(point for placed in trial.values() for point in placed["ports"])
            if any(count != 1 for count in body_counts.values()):
                continue
            if any(count != 2 for count in port_counts.values()) or len(port_counts) != 4:
                continue
            if set(body_counts) & set(port_counts):
                continue

            all_points = set(body_counts) | set(port_counts)
            xs = [x for x, _ in all_points]
            ys = [y for _, y in all_points]
            bbox = (min(xs), min(ys), max(xs), max(ys))
            width = bbox[2] - bbox[0] + 1
            height = bbox[3] - bbox[1] + 1
            if width > 21 or height > 21:
                continue
            solutions.append((width * height, width + height, order, turns, reversed_flags, bbox, trial))

solutions.sort(key=lambda item: (item[0], item[1], item[2], item[3], item[4]))
print("VALID", len(solutions))
for area, perimeter, order, turns, reversed_flags, bbox, trial in solutions[:20]:
    print("solution", "area", area, "order", order, "turns", turns, "reverse", reversed_flags, "bbox", bbox)
    for name in order:
        print(" ", name, "ports", sorted(trial[name]["ports"]), "body", sorted(trial[name]["body"]))
