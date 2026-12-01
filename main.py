#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam — entry program.

Writes the entry image to /output/entry.png. The artwork is the
robot.png file shipped in this repository: a tiny cream-and-orange
robot buddy holding a steaming cup of coffee, drawn for this bounty
as a warm, cozy indie-game icon.

The run is fully deterministic: it copies the shipped PNG byte for
byte, so every run produces the identical /output/entry.png.
"""

import hashlib
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "robot.png")
DEST_DIR = "/output"
DEST = os.path.join(DEST_DIR, "entry.png")

MAX_BYTES = 1_048_576
WANT_WIDTH = 1024
WANT_HEIGHT = 1024


def png_dimensions(path):
    """Read width/height from a PNG IHDR chunk using only the stdlib."""
    with open(path, "rb") as f:
        header = f.read(33)
    if len(header) < 33 or header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk where expected")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def main():
    if not os.path.isfile(SOURCE):
        print("missing artwork: robot.png", file=sys.stderr)
        return 1
    os.makedirs(DEST_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    # The grader collects outputs as another user: leave the file
    # world-readable (never touch the /output directory itself).
    os.chmod(DEST, 0o644)
    # Determinism guard: the emitted file must be byte-identical to the
    # shipped artwork, so two runs can never drift apart.
    with open(SOURCE, "rb") as f:
        source_sha = hashlib.sha256(f.read()).hexdigest()
    with open(DEST, "rb") as f:
        dest_sha = hashlib.sha256(f.read()).hexdigest()
    if source_sha != dest_sha:
        print("entry.png differs from robot.png", file=sys.stderr)
        return 1
    size = os.path.getsize(DEST)
    width, height = png_dimensions(DEST)
    if size > MAX_BYTES:
        print(f"entry.png too large: {size} bytes", file=sys.stderr)
        return 1
    if (width, height) != (WANT_WIDTH, WANT_HEIGHT):
        print(f"entry.png wrong size: {width}x{height}", file=sys.stderr)
        return 1
    print(f"wrote {DEST}: {width}x{height} PNG, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
