#!/usr/bin/env python3
"""Entry for make.fun news-image-20261129.

Copies the poster image (entry.png, drawn by draw_poster.py from news
first reported on Sunday 29 November 2026) to the output directory.
Deterministic: the same bytes every run, no network, stdlib only.
"""
import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
