#!/usr/bin/env python3
"""Render 'The Cat Clearly Did Not Knock Over That Mug' as a 1024x1024 PNG.

Python standard library only (zlib/struct for the PNG encoder, no Pillow).
The scene is drawn as flat vector shapes on a 2x supersampled canvas and
box-downsampled for clean anti-aliased edges: a plump orange tabby sitting
upright and innocent on the right of a morning kitchen table, a tipped blue
mug on the left, spilled coffee flowing to the table edge, and a trail of
big wet paw prints leading straight to the cat. No text, no people.
"""
import math
import os
import struct
import sys
import zlib
from pathlib import Path

W = H = 1024
SS = 2                      # supersampling factor
CW, CH = W * SS, H * SS
buf = bytearray(CW * CH * 3)


def _set(x, y, rgb):
    i = (y * CW + x) * 3
    buf[i], buf[i + 1], buf[i + 2] = rgb


def _bbox(x0, y0, x1, y1):
    return (max(0, int(math.floor(x0 * SS))), max(0, int(math.floor(y0 * SS))),
            min(CW - 1, int(math.ceil(x1 * SS))), min(CH - 1, int(math.ceil(y1 * SS))))


def rect(x0, y0, x1, y1, rgb):
    ax, ay, bx, by = _bbox(x0, y0, x1, y1)
    row = bytes(rgb) * (bx - ax + 1)
    for y in range(ay, by + 1):
        i = (y * CW + ax) * 3
        buf[i:i + len(row)] = row


def vgrad(x0, y0, x1, y1, top, bottom):
    ax, ay, bx, by = _bbox(x0, y0, x1, y1)
    span = max(1, by - ay)
    for y in range(ay, by + 1):
        t = (y - ay) / span
        rgb = tuple(round(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        row = bytes(rgb) * (bx - ax + 1)
        i = (y * CW + ax) * 3
        buf[i:i + len(row)] = row


def ellipse(cx, cy, rx, ry, rgb, rot=0.0):
    if rot == 0.0:
        ay = max(0, int(math.floor((cy - ry) * SS)))
        by = min(CH - 1, int(math.ceil((cy + ry) * SS)))
        for y in range(ay, by + 1):
            v = ((y + 0.5) / SS - cy) / ry
            if abs(v) >= 1.0:
                continue
            half = rx * math.sqrt(1.0 - v * v)
            ax = max(0, int(math.ceil((cx - half) * SS - 0.5)))
            bx = min(CW - 1, int(math.floor((cx + half) * SS - 0.5)))
            if bx >= ax:
                row = bytes(rgb) * (bx - ax + 1)
                i = (y * CW + ax) * 3
                buf[i:i + len(row)] = row
        return
    r = max(rx, ry)
    ax, ay, bx, by = _bbox(cx - r, cy - r, cx + r, cy + r)
    cosr, sinr = math.cos(rot), math.sin(rot)
    for y in range(ay, by + 1):
        py = (y + 0.5) / SS - cy
        for x in range(ax, bx + 1):
            px = (x + 0.5) / SS - cx
            u = (px * cosr + py * sinr) / rx
            v = (-px * sinr + py * cosr) / ry
            if u * u + v * v <= 1.0:
                _set(x, y, rgb)


def polygon(points, rgb):
    xs = [p[0] for p in points]; ys = [p[1] for p in points]
    ax, ay, bx, by = _bbox(min(xs), min(ys), max(xs), max(ys))
    n = len(points)
    for y in range(ay, by + 1):
        py = (y + 0.5) / SS
        nodes = []
        for i in range(n):
            x1, y1 = points[i]; x2, y2 = points[(i + 1) % n]
            if (y1 <= py < y2) or (y2 <= py < y1):
                nodes.append(x1 + (py - y1) / (y2 - y1) * (x2 - x1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            sx = max(ax, int(math.ceil(nodes[i] * SS - 0.5)))
            ex = min(bx, int(math.floor(nodes[i + 1] * SS - 0.5)))
            if ex >= sx:
                row = bytes(rgb) * (ex - sx + 1)
                j = (y * CW + sx) * 3
                buf[j:j + len(row)] = row


def capsule(x1, y1, x2, y2, width, rgb):
    r = width / 2
    ax, ay, bx, by = _bbox(min(x1, x2) - r, min(y1, y2) - r,
                           max(x1, x2) + r, max(y1, y2) + r)
    dx, dy = x2 - x1, y2 - y1
    length2 = dx * dx + dy * dy or 1.0
    for y in range(ay, by + 1):
        py = (y + 0.5) / SS
        for x in range(ax, bx + 1):
            px = (x + 0.5) / SS
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / length2))
            qx, qy = x1 + t * dx - px, y1 + t * dy - py
            if qx * qx + qy * qy <= r * r:
                _set(x, y, rgb)


def polyline(points, width, rgb):
    for a, b in zip(points, points[1:]):
        capsule(a[0], a[1], b[0], b[1], width, rgb)


def arc(cx, cy, rx, ry, a0, a1, width, rgb, steps=90):
    pts = []
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    polyline(pts, width, rgb)


def bezier(p0, p1, p2, p3, width, rgb, steps=60):
    pts = []
    for i in range(steps + 1):
        t = i / steps; u = 1 - t
        pts.append((u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                    u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]))
    polyline(pts, width, rgb)


def blob(cx, cy, rx, ry, wobble, rgb, seed=0.0):
    pts = []
    for i in range(72):
        a = 2 * math.pi * i / 72
        k = 1 + wobble * math.sin(3 * a + seed) + 0.6 * wobble * math.sin(5 * a + seed * 2)
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    polygon(pts, rgb)


def paw(cx, cy, size, rot, rgb):
    """One big wet paw print: main pad plus four toes, rotated by rot."""
    cosr, sinr = math.cos(rot), math.sin(rot)

    def place(dx, dy, rx, ry):
        ellipse(cx + dx * cosr - dy * sinr, cy + dx * sinr + dy * cosr,
                rx, ry, rgb, rot)
    place(0, size * 0.28, size * 0.52, size * 0.40)
    for dx, dy in ((-0.62, -0.28), (-0.22, -0.52), (0.22, -0.52), (0.62, -0.28)):
        place(dx * size, dy * size, size * 0.20, size * 0.27)


# Palette
CREAM = (250, 238, 214); WALL_B = (243, 214, 170)
TILE = (196, 222, 210); TILE_LN = (168, 198, 186)
WOOD = (196, 138, 86); WOOD_D = (150, 98, 58); WOOD_L = (219, 168, 112)
ORANGE = (240, 148, 52); ORANGE_D = (205, 108, 32); ORANGE_L = (252, 183, 96)
CAT_CREAM = (255, 240, 216); PINK = (244, 150, 150)
BLUE = (52, 116, 196); BLUE_D = (34, 82, 150); BLUE_L = (110, 168, 230)
COFFEE = (92, 52, 28); COFFEE_D = (64, 34, 18); COFFEE_L = (140, 90, 52)
INK = (52, 36, 28); WHITE = (255, 252, 246); GREY = (178, 184, 190)


def draw():
    # Morning kitchen wall + tiled backsplash
    vgrad(0, 0, 1024, 640, CREAM, WALL_B)
    rect(0, 470, 1024, 648, TILE)
    for x in range(0, 1025, 128):
        rect(x, 470, x + 5, 648, TILE_LN)
    rect(0, 552, 1024, 557, TILE_LN)
    rect(0, 462, 1024, 474, (222, 190, 150))

    # Window with morning sun, top left
    rect(84, 62, 396, 392, (255, 250, 238))
    vgrad(104, 82, 376, 372, (168, 216, 246), (252, 230, 178))
    ellipse(168, 158, 52, 52, (255, 214, 92))
    ellipse(168, 158, 38, 38, (255, 230, 140))
    blob(300, 150, 62, 22, 0.10, WHITE, 1.0)
    blob(210, 250, 76, 24, 0.10, (255, 246, 230), 2.0)
    rect(232, 82, 248, 372, (255, 250, 238))
    rect(104, 218, 376, 234, (255, 250, 238))
    polygon([(84, 62), (150, 62), (128, 392), (84, 392)], (232, 120, 110))
    polygon([(396, 62), (330, 62), (352, 392), (396, 392)], (232, 120, 110))
    rect(70, 388, 410, 406, (222, 190, 150))
    # little plant on the sill
    polygon([(452, 406), (508, 406), (496, 352), (464, 352)], (206, 110, 72))
    for dx, dy in ((-26, -46), (0, -66), (26, -46), (-12, -30), (14, -32)):
        ellipse(480 + dx, 352 + dy, 15, 30, (86, 160, 92), dx * 0.02)

    # Hanging pan / clock hints on the right wall (simple, calm)
    ellipse(872, 150, 66, 66, WHITE)
    arc(872, 150, 62, 62, 0, 2 * math.pi, 9, (150, 104, 70))
    capsule(872, 150, 872, 108, 8, INK)
    capsule(872, 150, 904, 166, 8, INK)
    ellipse(872, 150, 8, 8, INK)

    # Table: top plane + front edge
    polygon([(0, 648), (1024, 648), (1024, 920), (0, 920)], WOOD)
    polygon([(0, 920), (1024, 920), (1024, 1024), (0, 1024)], WOOD_D)
    rect(0, 914, 1024, 926, WOOD_L)
    for y, wdt in ((712, 4), (792, 5), (862, 5)):
        rect(0, y, 1024, y + wdt, (176, 120, 72))
    # warm light pool on the table
    ellipse(430, 760, 430, 120, (210, 156, 100))

    # --- Spilled coffee (drawn before mug/cat so they sit on top) ---
    blob(300, 800, 235, 82, 0.14, COFFEE, 0.7)
    blob(300, 792, 200, 64, 0.12, COFFEE_D, 1.9)
    blob(268, 778, 120, 34, 0.10, COFFEE_L, 3.1)
    # stream flowing to the front edge, then dripping down it
    polygon([(150, 838), (212, 838), (196, 924), (164, 924)], COFFEE)
    polygon([(164, 924), (196, 924), (192, 992), (168, 992)], COFFEE_D)
    ellipse(180, 996, 15, 20, COFFEE_D)
    blob(96, 872, 44, 16, 0.18, COFFEE, 4.0)
    blob(512, 856, 52, 18, 0.18, COFFEE, 5.0)
    for cx, cy, r in ((120, 742, 13), (486, 736, 11), (548, 800, 9), (70, 800, 10)):
        ellipse(cx, cy, r, r * 0.55, COFFEE)

    # Spoon lying in the spill
    capsule(318, 862, 438, 806, 17, GREY)
    capsule(318, 862, 438, 806, 8, (214, 220, 226))
    ellipse(464, 796, 40, 24, GREY, -0.42)
    ellipse(464, 796, 29, 16, (222, 228, 234), -0.42)
    ellipse(458, 792, 16, 8, COFFEE_L, -0.42)

    # --- Tipped blue mug on the left, mouth facing the spill ---
    # handle first (behind body)
    arc(252, 648, 60, 52, math.pi * 0.95, math.pi * 2.05, 30, BLUE_D)
    arc(252, 648, 60, 52, math.pi * 0.95, math.pi * 2.05, 18, BLUE)
    # body: rotated rectangle leaning on its side
    polygon([(196, 612), (356, 668), (322, 792), (162, 736)], BLUE)
    polygon([(196, 612), (356, 668), (344, 712), (184, 656)], BLUE_L)
    polygon([(184, 700), (334, 752), (322, 792), (162, 736)], BLUE_D)
    # white stripe + dot pattern on the mug
    polyline([(206, 668), (348, 716)], 13, WHITE)
    for t in (0.18, 0.42, 0.66, 0.88):
        ellipse(206 + 142 * t, 668 + 48 * t, 9, 9, BLUE)
    # open mouth (ellipse) with dark coffee inside, coffee pouring out
    ellipse(336, 730, 34, 66, WHITE, 0.42)
    ellipse(336, 730, 26, 56, COFFEE_D, 0.42)
    ellipse(328, 706, 12, 24, COFFEE_L, 0.42)
    polygon([(330, 772), (362, 786), (398, 830), (352, 836)], COFFEE)
    # base rim
    ellipse(180, 674, 24, 62, BLUE_D, 0.42)
    ellipse(184, 674, 15, 50, BLUE, 0.42)
    # steam curls above the spill
    for x0, ph in ((250, 0.0), (330, 1.6), (410, 3.0)):
        bezier((x0, 700), (x0 - 26, 648), (x0 + 26, 604), (x0 - 6, 548),
               9, (238, 246, 248))  # pale steam, visible on tile and wall

    # --- Wet paw-print trail: big, dark, leading from spill to the cat ---
    paw(436, 870, 40, -0.16, COFFEE_D)
    paw(512, 896, 42, 0.13, COFFEE_D)
    paw(584, 868, 44, -0.13, COFFEE_D)
    paw(654, 894, 46, 0.11, COFFEE_D)

    # --- The cat: plump orange tabby, sitting upright, right side ---
    cx = 820
    # soft shadow
    ellipse(cx, 908, 196, 34, (166, 112, 66))
    # haunches + body
    ellipse(cx - 104, 800, 78, 112, ORANGE)
    ellipse(cx + 104, 800, 78, 112, ORANGE)
    ellipse(cx, 716, 148, 196, ORANGE)
    ellipse(cx, 764, 104, 138, CAT_CREAM)      # cream belly/chest
    # body stripes on the sides
    for sx, sy in ((-136, 660), (-144, 724), (136, 660), (144, 724)):
        capsule(cx + sx, sy, cx + sx * 0.82, sy + 12, 17, ORANGE_D)
    # tail curled neatly around the base, across the front
    arc(cx, 798, 172, 72, 0.06 * math.pi, 0.96 * math.pi, 58, ORANGE_D)
    arc(cx, 798, 172, 72, 0.06 * math.pi, 0.96 * math.pi, 46, ORANGE)
    for a in (0.22, 0.40, 0.60, 0.79):
        tx = cx + 172 * math.cos(a * math.pi)
        ty = 798 + 72 * math.sin(a * math.pi)
        capsule(tx, ty - 20, tx, ty + 20, 15, ORANGE_D)
    ellipse(cx - 168, 820, 34, 27, ORANGE_L)   # tail tip
    # front legs: straight, parallel, paws side by side (very proper)
    for dx in (-46, 46):
        capsule(cx + dx, 756, cx + dx, 880, 58, ORANGE)
        ellipse(cx + dx, 890, 38, 24, ORANGE_L)
        for toe in (-14, 0, 14):
            capsule(cx + dx + toe, 884, cx + dx + toe, 900, 5, ORANGE_D)
    # coffee drops on the left front paw (the evidence)
    ellipse(cx - 58, 884, 13, 9, COFFEE_D)
    ellipse(cx - 34, 898, 10, 7, COFFEE_D)
    ellipse(cx - 50, 812, 9, 13, COFFEE_D)
    # ears
    polygon([(cx - 118, 452), (cx - 96, 330), (cx - 18, 408)], ORANGE)
    polygon([(cx + 118, 452), (cx + 96, 330), (cx + 18, 408)], ORANGE)
    polygon([(cx - 98, 430), (cx - 88, 362), (cx - 40, 406)], PINK)
    polygon([(cx + 98, 430), (cx + 88, 362), (cx + 40, 406)], PINK)
    # head
    ellipse(cx, 500, 134, 122, ORANGE)
    ellipse(cx, 548, 92, 72, CAT_CREAM)        # muzzle/chin area
    # forehead + cheek stripes
    for dx in (-44, 0, 44):
        capsule(cx + dx, 392, cx + dx, 430, 15, ORANGE_D)
    for sx, sy in ((-120, 500), (-114, 540), (120, 500), (114, 540)):
        capsule(cx + sx, sy, cx + sx * 0.84, sy + 6, 13, ORANGE_D)
    # wide innocent eyes staring straight at the viewer
    for dx in (-56, 56):
        ellipse(cx + dx, 494, 34, 40, WHITE)
        ellipse(cx + dx, 498, 24, 31, (70, 140, 84))
        ellipse(cx + dx, 500, 13, 20, INK)
        ellipse(cx + dx - 8, 486, 8, 8, WHITE)
        ellipse(cx + dx + 9, 512, 4, 4, WHITE)
        arc(cx + dx, 488, 36, 42, math.pi * 1.08, math.pi * 1.92, 7, INK)
    # raised innocent brows
    arc(cx - 56, 446, 34, 20, math.pi * 1.15, math.pi * 1.85, 8, ORANGE_D)
    arc(cx + 56, 446, 34, 20, math.pi * 1.15, math.pi * 1.85, 8, ORANGE_D)
    # nose + tiny 'who, me?' mouth
    polygon([(cx - 15, 542), (cx + 15, 542), (cx, 560)], PINK)
    arc(cx - 16, 556, 17, 14, 0.1 * math.pi, 0.95 * math.pi, 6, INK)
    arc(cx + 16, 556, 17, 14, 0.05 * math.pi, 0.9 * math.pi, 6, INK)
    # blush + whiskers
    ellipse(cx - 102, 552, 26, 15, (250, 178, 150))
    ellipse(cx + 102, 552, 26, 15, (250, 178, 150))
    for sgn in (-1, 1):
        for dy, tilt in ((-14, -16), (2, 0), (18, 16)):
            capsule(cx + sgn * 52, 548 + dy, cx + sgn * 168, 548 + dy + tilt,
                    5, (255, 250, 240))


def render_png() -> bytes:
    draw()
    # box-downsample SSxSS -> final pixels, one filter-0 row each
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            r = g = b = 0
            for dy in range(SS):
                base = ((y * SS + dy) * CW + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    r += buf[i]; g += buf[i + 1]; b += buf[i + 2]
            n = SS * SS
            raw += bytes((r // n, g // n, b // n))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)  # 8-bit RGB
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def target_paths():
    paths = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        paths.append(Path(env_dir) / "entry.png")
    paths.append(Path("/output/entry.png"))
    paths.append(Path(__file__).resolve().parent / "entry.png")
    unique = []
    for p in paths:
        if p not in unique:
            unique.append(p)
    return unique


def main() -> int:
    png = render_png()
    if not png.startswith(b"\x89PNG\r\n\x1a\n"):
        print("render failed: not a PNG", file=sys.stderr)
        return 1
    successes = 0
    for target in target_paths():
        try:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(png)
            if target.read_bytes() != png:
                raise OSError(f"readback mismatch for {target}")
            successes += 1
            print(f"wrote {target} ({len(png)} bytes, {W}x{H})")
        except OSError:
            continue  # best-effort per target
    if successes == 0:
        print("could not write entry.png to any output target", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
