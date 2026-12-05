#!/usr/bin/env python3
"""The Golden Nest -- one egg, one legendary breakfast.

Reads the plate photograph (plate.png, shipped beside this script) and
writes it to /output/entry.png, the single image the make.fun judge sees.

The dish: one sunny-side-up egg with a glossy yolk, nested in a crispy
shredded-potato nest, with chives, smoked paprika, toasted sourdough
soldiers and sauteed mushrooms -- everything from one egg and what was
already in the kitchen.

Usage:
    python3 main.py [output_path]
Defaults to /output/entry.png. Standard library only, no network.
"""

import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLATE = os.path.join(HERE, "plate.png")
DEFAULT_OUTPUT = "/output/entry.png"

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(data):
    """Return (width, height) parsed from a PNG IHDR chunk."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def main(argv):
    output = argv[1] if len(argv) > 1 else DEFAULT_OUTPUT
    if not os.path.exists(PLATE):
        print(f"missing plate photograph: {PLATE}", file=sys.stderr)
        return 1
    with open(PLATE, "rb") as handle:
        data = handle.read()
    width, height = png_dimensions(data)
    if len(data) > MAX_BYTES:
        print(f"plate is {len(data)} bytes, over the 1 MiB gate", file=sys.stderr)
        return 1
    if width > MAX_SIDE or height > MAX_SIDE:
        print(f"plate is {width}x{height}, over the 1024x1024 gate", file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(output) or ".", exist_ok=True)
    with open(output, "wb") as handle:
        handle.write(data)
    # Post-write verification: the file on disk must be byte-identical to
    # the plate we shipped, so a partial write can never pass silently.
    with open(output, "rb") as handle:
        written = handle.read()
    if written != data:
        print("verification failed: output differs from plate.png", file=sys.stderr)
        return 1
    digest = hashlib.sha256(written).hexdigest()
    print(f"wrote {output}: {width}x{height} PNG, {len(data)} bytes")
    print(f"verified byte-identical, sha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
