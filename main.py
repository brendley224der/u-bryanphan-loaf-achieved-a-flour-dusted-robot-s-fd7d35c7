#!/usr/bin/env python3
"""Loaf Achieved: A Flour-Dusted Robot's First Sourdough (program/v1).

Writes one picture to /output/entry.png: a tiny earnest kitchen robot,
apron and face dusted white with flour, one glowing eye squinting with
pride, both arms hoisting a hilariously lopsided sourdough loaf that
leans and droops off its wooden board, a tipped flour sack beside it.

The picture was AI-generated during the build session and ships with
this repository as entry.jpg. This program is pure Python standard
library: it validates the shipped image against the competition gate
(a whole JPEG, at most 1,048,576 bytes, at most 1024 by 1024 pixels)
and writes it to /output/entry.png, which the gate accepts as a whole
PNG or JPEG.

Usage:
    python3 main.py            # writes /output/entry.png
    python3 main.py <path>     # local test: write to <path> instead
"""

import hashlib
import os
import sys

# Integrity pin: the exact picture judged must be the one shipped here.
EXPECTED_SHA256 = (
    "a4c592ce934f4ca7126bf7c38ebf27c757054fef81b22081bd4555ef78902551"
)
MAX_BYTES = 1_048_576
MAX_DIMENSION = 1024

# JPEG Start-Of-Frame markers that carry the frame dimensions.
SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
               0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF}


def jpeg_dimensions(data):
    """Return (width, height) parsed from a JPEG byte string."""
    if len(data) < 4 or data[0:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: missing SOI marker")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("corrupt JPEG: expected marker at %d" % pos)
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = (data[pos + 2] << 8) | data[pos + 3]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            raise ValueError("corrupt JPEG: bad segment length")
        if marker in SOF_MARKERS:
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return width, height
        pos += 2 + seg_len
    raise ValueError("no SOF marker found in JPEG")


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    out = argv[1] if len(argv) > 1 else "/output/entry.png"

    with open(src, "rb") as fh:
        data = fh.read()

    if hashlib.sha256(data).hexdigest() != EXPECTED_SHA256:
        print("FAIL: entry.jpg sha256 mismatch", file=sys.stderr)
        return 1
    if len(data) > MAX_BYTES:
        print("FAIL: entry.jpg is %d bytes, over the %d-byte cap"
              % (len(data), MAX_BYTES), file=sys.stderr)
        return 1
    if data[-2:] != b"\xff\xd9":
        print("FAIL: entry.jpg is truncated (missing EOI marker)",
              file=sys.stderr)
        return 1
    width, height = jpeg_dimensions(data)
    if width > MAX_DIMENSION or height > MAX_DIMENSION:
        print("FAIL: entry.jpg is %dx%d, over the %dx%d cap"
              % (width, height, MAX_DIMENSION, MAX_DIMENSION),
              file=sys.stderr)
        return 1

    out_dir = os.path.dirname(out)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(out, "wb") as fh:
        fh.write(data)

    print("wrote %s (%dx%d JPEG, %d bytes)" % (out, width, height, len(data)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
