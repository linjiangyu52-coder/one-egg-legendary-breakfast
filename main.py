#!/usr/bin/env python3
"""One Egg, One Legendary Breakfast -- make.fun entry.

The dish: "The Sunrise Toast". One egg, sunny-side-up, its yolk glowing
like a sunrise over thick sourdough toast, with toast soldiers, a roasted
cherry tomato, chilli oil, flaky salt and chives, plus a cup of black
coffee in soft-focus morning light. Everything on the plate comes from
one egg and plain ingredients already in the kitchen.

The finished plate photograph ships beside this program as plate.png.
This program is deterministic and needs no network: it reads plate.png,
self-checks the competition's image gate (a whole PNG, at most 1 MiB,
at most 1024 by 1024 pixels), and writes the image to /output/entry.png.
Standard library only.
"""

import os
import struct
import sys

PLATE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plate.png")
OUTPUT_PATH = "/output/entry.png"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def png_dimensions(data: bytes) -> tuple:
    """Return (width, height) from a PNG's IHDR chunk, or raise ValueError."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file (bad magic bytes)")
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise ValueError("not a PNG file (missing IHDR chunk)")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_gate(data: bytes) -> tuple:
    """Enforce the competition's image gate; return (width, height)."""
    if len(data) > MAX_BYTES:
        raise ValueError(
            f"image is {len(data)} bytes, over the {MAX_BYTES} byte limit"
        )
    width, height = png_dimensions(data)
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(
            f"image is {width}x{height}, over the {MAX_SIDE}x{MAX_SIDE} limit"
        )
    return width, height


def main(argv=None) -> int:
    output_path = argv[1] if argv and len(argv) > 1 else OUTPUT_PATH
    try:
        with open(PLATE_PATH, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        print(f"error: {PLATE_PATH} is missing (plate.png ships beside main.py)",
              file=sys.stderr)
        return 1
    width, height = check_gate(data)
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        f.write(data)
    print(f"wrote {output_path}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
