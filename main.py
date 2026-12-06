#!/usr/bin/env python3
"""Stage the finished front page for the make.fun grader.

Contest: news-image-20261205 — "Sum up 5 December's world news in one
image". The picture itself (entry.png, drawn by draw3.py and committed
beside this file) is the whole entry: thirty dated stories from Saturday
5 December 2026 on one illustrated front page.

The grading container has no Pillow and no network, so this program
does not draw anything. It copies the committed picture into the output
folder — MAKEFUN_OUTPUT_DIR when set, otherwise /output — and then
re-reads the staged copy to prove it is a real PNG inside the gate's
limits (at most 1024x1024 and 1,048,576 bytes). Because the same file is
copied every time, repeated runs are byte-for-byte identical.

    python3 main.py
"""

from __future__ import annotations

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024
PNG_HEAD = b"\x89PNG\r\n\x1a\n"
FRAME_MARKERS = frozenset(
    (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF)
)


def picture_here() -> str:
    """The committed entry.png sitting next to this script."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "entry.png")


def output_folder() -> str:
    """Where the grader looks: the env override, else /output."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def dimensions(blob: bytes):
    """(width, height) parsed from a PNG IHDR or a JPEG frame header.

    Returns None for anything else. PNG keeps its size in the first
    chunk; JPEG needs a short walk over its header segments.
    """
    if len(blob) >= 24 and blob[:8] == PNG_HEAD and blob[12:16] == b"IHDR":
        return struct.unpack(">II", blob[16:24])
    if not blob.startswith(b"\xff\xd8\xff"):
        return None
    pos = 2
    while pos + 9 <= len(blob) and blob[pos] == 0xFF:
        marker = blob[pos + 1]
        if marker == 0xFF:
            pos += 1
        elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
            pos += 2
        elif marker in FRAME_MARKERS:
            height, width = struct.unpack(">HH", blob[pos + 5:pos + 9])
            return width, height
        elif marker in (0xD9, 0xDA):
            return None
        else:
            pos += 2 + struct.unpack(">H", blob[pos + 2:pos + 4])[0]
    return None


def problems_for(path: str) -> list:
    """Gate breaches for the file at path; an empty list means it fits."""
    with open(path, "rb") as fh:
        blob = fh.read(2 * 1024 * 1024)
    found = []
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        found.append(f"{size:,} bytes is over the {MAX_BYTES:,} limit")
    dims = dimensions(blob)
    if dims is None:
        found.append("size unreadable: not a PNG or parseable JPEG")
    else:
        w, h = dims
        if w > MAX_SIDE or h > MAX_SIDE:
            found.append(f"{w}x{h} exceeds {MAX_SIDE}x{MAX_SIDE}")
        if w < 1 or h < 1:
            found.append(f"{w}x{h} is degenerate")
    return found


def report_on(path: str) -> None:
    """Print what the staged file actually is, read from its own bytes."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    is_png = head[:8] == PNG_HEAD and head[12:16] == b"IHDR"
    print(f"check {path}: PNG signature {'OK' if is_png else 'MISSING'}")
    dims = dimensions(head) if is_png else None
    if dims is None:
        print("check: dimensions could not be read")
    else:
        print(f"check: {dims[0]}x{dims[1]} pixels, "
              f"{os.path.getsize(path):,} bytes")


def run() -> int:
    target = os.path.join(output_folder(), "entry.png")
    folder = os.path.dirname(target)
    if folder:
        os.makedirs(folder, exist_ok=True)
    shutil.copyfile(picture_here(), target)
    print(f"staged {target}")
    report_on(target)
    issues = problems_for(target)
    for issue in issues:
        print(f"warning: {issue}", file=sys.stderr)
    if issues:
        print("error: staged picture breaks a gate limit", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())
