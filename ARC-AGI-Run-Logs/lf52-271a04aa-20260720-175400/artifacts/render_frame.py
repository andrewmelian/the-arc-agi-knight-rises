#!/usr/bin/env python3
import re
import struct
import subprocess
import zlib
from pathlib import Path

SESSION = "arc-lf52-271a04aa-api-20260720-175239-09"
OUT = Path(__file__).with_name("current-frame.png")

text = subprocess.check_output(
    ["tmux", "capture-pane", "-p", "-t", SESSION, "-S", "-2000"],
    text=True,
)
rows = {}
for line in text.splitlines():
    if line.startswith("game="):
        rows = {}
    match = re.match(r"^(\d{2}) ([0-9A-F]{64})$", line)
    if match:
        rows[int(match.group(1))] = match.group(2)

if len(rows) != 64:
    raise SystemExit(f"Expected 64 rows, found {len(rows)}")

palette = [
    (0, 0, 0), (0, 116, 217), (255, 65, 54), (46, 204, 64),
    (255, 220, 0), (170, 170, 170), (240, 18, 190), (255, 133, 27),
    (127, 219, 255), (135, 12, 37), (180, 225, 255), (75, 0, 130),
    (180, 120, 255), (50, 205, 50), (64, 224, 208), (255, 255, 255),
]
scale = 12
width = height = 64 * scale
raw = bytearray()
for y in range(64):
    expanded = bytearray()
    for value in rows[y]:
        expanded.extend(bytes(palette[int(value, 16)]) * scale)
    for _ in range(scale):
        raw.append(0)
        raw.extend(expanded)

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

png = bytearray(b"\x89PNG\r\n\x1a\n")
png.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)))
png.extend(chunk(b"IDAT", zlib.compress(bytes(raw), 9)))
png.extend(chunk(b"IEND", b""))
OUT.write_bytes(png)
print(OUT)
