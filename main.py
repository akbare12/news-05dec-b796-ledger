#!/usr/bin/env python3
"""Copy the pre-rendered entry image to the grader output directory.

Standard library only: the artwork is rendered at build time by gen.py
(which uses Pillow) and committed as entry.png; this runner just copies it.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    size = os.path.getsize(dst)
    print(f"copied {src} -> {dst} ({size} bytes)")


if __name__ == "__main__":
    main()
