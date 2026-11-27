#!/usr/bin/env python3
"""Delivery program: copies the committed entry.png to /output byte-for-byte.
Standard library only. The picture itself is drawn at build time by draw.py
and committed as entry.png, because the grading image has no imaging library.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT = "/output"


def main() -> int:
    if not os.path.isfile(SRC):
        print("entry.png missing next to main.py", file=sys.stderr)
        return 1
    os.makedirs(OUT, exist_ok=True)
    dst = os.path.join(OUT, "entry.png")
    shutil.copyfile(SRC, dst)
    if os.path.getsize(dst) != os.path.getsize(SRC):
        print("copy size mismatch", file=sys.stderr)
        return 1
    print("handed in:", dst, os.path.getsize(dst), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
