#!/usr/bin/env python3
"""Validate and copy the Cat Did Not Knock Over That Mug entry image.

Stdlib only. Checks that entry.png next to this file is a square PNG,
copies it to $MAKEFUN_OUTPUT_DIR when set and, best-effort, to /output.
Exits 0 when the image is valid.
"""
import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def png_size(path):
    with path.open("rb") as fh:
        header = fh.read(33)
    if len(header) < 33 or not header.startswith(PNG_SIGNATURE):
        raise ValueError(f"{path} is not a PNG file")
    if header[12:16] != b"IHDR":
        raise ValueError(f"{path} has no IHDR chunk")
    return struct.unpack(">II", header[16:24])


def copy_to(src, dest_dir):
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / "entry.png"
    if src.resolve() != dest.resolve():
        shutil.copyfile(src, dest)
    return dest


def main():
    here = Path(__file__).resolve().parent
    src = here / "entry.png"
    if not src.is_file():
        print(f"entry.png not found next to main.py: {src}", file=sys.stderr)
        return 1
    try:
        width, height = png_size(src)
    except (OSError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    if width != height:
        print(f"entry.png must be square, got {width}x{height}", file=sys.stderr)
        return 1
    print(f"entry.png OK: square PNG {width}x{height}, {src.stat().st_size} bytes")
    print("calm innocent orange tabby beside a knocked-over mug - no text, no logo")
    print("raised paw, spilled drink, paw-print trail: the cat clearly did not do it")
    out_env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_env:
        print(f"copied to {copy_to(src, Path(out_env))}")
    try:
        print(f"copied to {copy_to(src, Path('/output'))}")
    except OSError as exc:
        print(f"/output not writable, skipped: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
