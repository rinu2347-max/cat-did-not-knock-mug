#!/usr/bin/env python3
"""Stdlib tests for main.py PNG validation."""
import struct
import tempfile
import unittest
import zlib
from pathlib import Path

import main


def make_png(path, width, height):
    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw = b"".join(b"\x00" + b"\xff\x00\x00" * width for _ in range(height))
    path.write_bytes(
        main.PNG_SIGNATURE
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


class PngSizeTests(unittest.TestCase):
    def test_square_entry(self):
        here = Path(__file__).resolve().parent
        width, height = main.png_size(here / "entry.png")
        self.assertEqual(width, height)
        self.assertEqual((width, height), (1024, 1024))

    def test_reads_dimensions(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.png"
            make_png(p, 4, 2)
            self.assertEqual(main.png_size(p), (4, 2))

    def test_rejects_non_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "x.png"
            p.write_bytes(b"not a png at all, definitely not")
            with self.assertRaises(ValueError):
                main.png_size(p)

    def test_copy_to(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "entry.png"
            make_png(src, 2, 2)
            dest = main.copy_to(src, Path(tmp) / "out")
            self.assertTrue(dest.is_file())
            self.assertEqual(dest.read_bytes(), src.read_bytes())


if __name__ == "__main__":
    unittest.main()
