import sys

rows = []
for line in sys.stdin:
    line = line.rstrip("\n")
    if len(line) >= 67 and line[:2].isdigit() and line[2] == " ":
        rows.append(line[3:67])
rows = rows[-64:]
if len(rows) != 64:
    raise SystemExit(f"expected 64 rows, got {len(rows)}")

for size in (5, 4):
    tokens = []
    for y in range(64 - size + 1):
        for x in range(64 - size + 1):
            block = {rows[yy][xx] for yy in range(y, y + size) for xx in range(x, x + size)}
            if block == {"A"}:
                tokens.append((x, y))
    if tokens:
        break

base_x = tokens[0][0] % size
base_y = tokens[0][1] % size
print(f"size={size} base=({base_x},{base_y}) tokens={tokens}")

for y in range(base_y, 64 - size + 1, size):
    clean = []
    hazard = []
    pattern = []
    for x in range(base_x, 64 - size + 1, size):
        chars = {rows[yy][xx] for yy in range(y, y + size) for xx in range(x, x + size)}
        if chars <= {"5", "A"}:
            clean.append(x)
        elif "9" in chars:
            hazard.append(x)
        elif "8" in chars and "5" in chars:
            pattern.append(x)
    if clean or hazard or pattern:
        print(f"y={y:02d} clean={clean} hazard={hazard} pattern={pattern}")
