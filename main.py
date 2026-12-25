#!/usr/bin/env python3
"""Copy the wordless proud-cat illustration to /output/entry.png.

The picture itself ships beside this program as entry.png. This script
only validates that the shipped file is a whole 1024x1024 PNG within
the size cap, then copies it to the output location.
"""

import os
import shutil
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def check_png(path):
    """Return (width, height, size) or raise ValueError with the reason."""
    size = os.path.getsize(path)
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"entry.png is {size} bytes, outside 1..{MAX_BYTES}")
    with open(path, "rb") as handle:
        header = handle.read(24)
        # A whole PNG ends with the empty IEND chunk; a truncated copy
        # would pass the header checks yet fail the gate, so look.
        handle.seek(-12, os.SEEK_END)
        trailer = handle.read(12)
    if len(header) < 24 or not header.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    if trailer[4:8] != b"IEND":
        raise ValueError("entry.png is truncated: no IEND chunk at the end")
    if header[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", header[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    return width, height, size


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    width, height, size = check_png(source)
    output_dir = "/output" if os.path.isdir("/output") or os.access("/", os.W_OK) else os.path.join(here, "output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError:
        output_dir = os.path.join(here, "output")
        os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    shutil.copyfile(source, destination)
    # Re-validate what actually landed, not just what we meant to copy.
    out_width, out_height, out_size = check_png(destination)
    if (out_width, out_height, out_size) != (width, height, size):
        raise ValueError("copied entry.png does not match the shipped file")
    print(f"wrote {destination}: {width}x{height} PNG, {size} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
