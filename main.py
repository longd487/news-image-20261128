#!/usr/bin/env python3
"""Entrypoint for news-image-20261128.

Pure standard library: validates the bundled entry.png (PNG magic,
at most 1024x1024, at most 1 MiB) and copies it byte-for-byte to
$MAKEFUN_OUTPUT_DIR/entry.png. Runs with no network and no Pillow.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    with open(src, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("entry.png is not a PNG")
    if len(data) > MAX_BYTES:
        sys.exit("entry.png exceeds 1 MiB")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit("entry.png exceeds 1024x1024")
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
