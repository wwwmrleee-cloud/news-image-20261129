#!/usr/bin/env python3
"""Entry for make.fun news-image-20261129.

Copies the poster image (entry.png, drawn by draw_poster.py from news
first reported on Sunday 29 November 2026) to the output directory.
Deterministic: the same bytes every run, no network, stdlib only.
The output is verified before the program reports success: it must be
a whole PNG, 1024x1024, under 1 MiB, byte-identical to entry.png.
"""
import hashlib
import os
import shutil
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
EXPECT_W, EXPECT_H = 1024, 1024


def _png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if head[:8] != PNG_MAGIC:
        raise ValueError("not a PNG file")
    if head[12:16] != b"IHDR":
        raise ValueError("PNG has no IHDR chunk first")
    w = int.from_bytes(head[16:20], "big")
    h = int.from_bytes(head[20:24], "big")
    return w, h


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) > MAX_BYTES:
        raise ValueError("entry.png is over 1 MiB")
    w, h = _png_size(dst)
    if (w, h) != (EXPECT_W, EXPECT_H):
        raise ValueError(f"entry.png is {w}x{h}, expected 1024x1024")
    with open(src, "rb") as fh:
        want = hashlib.sha256(fh.read()).hexdigest()
    with open(dst, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if want != got:
        raise ValueError("output differs from entry.png")
    print(f"wrote {dst} ({w}x{h}, {os.path.getsize(dst)} bytes)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
