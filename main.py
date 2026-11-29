#!/usr/bin/env python3
"""Entrypoint for news-image-20261128.

Pure standard library: validates the bundled entry.png (PNG magic,
at most 1024x1024 with positive dimensions, at most 1 MiB, and a
complete IEND trailer so truncated files are rejected) and copies it
byte-for-byte to $MAKEFUN_OUTPUT_DIR/entry.png. Runs with no network
and no Pillow.
"""
import os
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024

# Standard 12-byte IEND trailer: length 0, "IEND", CRC 0xAE426082.
IEND_TRAILER = bytes.fromhex("0000000049454e44ae426082")


def check_iend_trailer(data):
    """Require the standard IEND trailer so a truncated file (missing
    its final chunk) is rejected instead of copied through."""
    if len(data) < 12 or data[-12:] != IEND_TRAILER:
        sys.exit("entry.png is truncated: missing IEND trailer")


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
    check_iend_trailer(data)
    width, height = struct.unpack(">II", data[16:24])
    if width <= 0 or height <= 0:
        sys.exit("entry.png has non-positive dimensions")
    if width > MAX_DIM or height > MAX_DIM:
        sys.exit("entry.png exceeds 1024x1024")
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(data)


if __name__ == "__main__":
    main()
