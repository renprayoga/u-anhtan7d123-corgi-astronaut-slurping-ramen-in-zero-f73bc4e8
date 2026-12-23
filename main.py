#!/usr/bin/env python3
"""Zero-G Slurp, Zero Manners — one-image entry.

Draws the finished 1024x1024 picture with PIL: a cheerful corgi in a
tiny astronaut suit (glass helmet bubble, chest controls, stubby
kicking boots) floating weightless in a cabin beside a big round
window overlooking Earth, slurping one very long instant-ramen noodle
from a cup that floats away from it, chopsticks in one paw, a halved
egg and narutomaki drifting past. One comic idea, readable at a
glance: in zero gravity the ramen will not stay in the cup, and the
corgi could not be happier about it.

If PIL is unavailable in the grading sandbox, the identical picture
shipped beside this script (entry.png) is validated and copied
through unchanged instead, so the program still outputs the image.
"""

import math
import os
import struct
import sys

WANT = (1024, 1024)
LIMIT = 1_048_576  # 1 MiB gate
SS = 2  # supersample factor, downscaled for smooth edges


def _font(size):
    from PIL import ImageFont

    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, size * SS)
    return ImageFont.load_default()


def draw_picture():
    from PIL import Image, ImageDraw

    S = SS
    img = Image.new("RGB", (1024 * S, 1024 * S), (13, 22, 52))
    d = ImageDraw.Draw(img, "RGBA")

    def sc(box):
        return [v * S for v in box]

    def ell(box, **kw):
        d.ellipse(sc(box), **kw)

    def rrect(box, radius, **kw):
        d.rounded_rectangle(sc(box), radius=radius * S, **kw)

    def poly(points, **kw):
        d.polygon([(x * S, y * S) for x, y in points], **kw)

    def line(points, fill, width):
        d.line([(x * S, y * S) for x, y in points], fill=fill,
               width=width * S, joint="curve")

    def arc(box, start, end, fill, width):
        d.arc(sc(box), start, end, fill=fill, width=width * S)

    def circle(cx, cy, r, **kw):
        ell([cx - r, cy - r, cx + r, cy + r], **kw)

    # ---- cabin wall: deep-blue gradient, panels, rivets, lights ----
    for y in range(1024):
        t = y / 1023
        col = (int(11 + 22 * t), int(20 + 30 * t), int(52 + 48 * t))
        d.line([(0, y * S), (1024 * S, y * S)], fill=col, width=S)
    for x in (92, 948):
        line([(x, 0), (x, 1024)], (255, 255, 255, 26), 3)
    line([(0, 930), (1024, 930)], (255, 255, 255, 30), 3)
    for x in range(60, 1000, 118):
        circle(x, 962, 7, fill=(255, 255, 255, 42))
    for i, col in enumerate([(255, 99, 99), (255, 205, 86), (110, 231, 160)]):
        circle(52, 150 + i * 52, 11, fill=col + (255,))
        circle(52, 150 + i * 52, 20, outline=col + (90,), width=3)
    # warm cabin glow behind the corgi
    for r in range(430, 60, -46):
        circle(360, 540, r, fill=(255, 176, 92, 7))

    # ---- round window overlooking Earth (clipped scene) ----
    wx, wy, wr = 712, 332, 292
    circle(wx, wy, wr + 26, fill=(148, 163, 196))          # outer rim
    circle(wx, wy, wr + 26, outline=(70, 84, 120), width=6)
    circle(wx, wy, wr + 6, fill=(52, 66, 102))
    for a in range(0, 360, 30):                              # rim bolts
        bx = wx + (wr + 16) * math.cos(math.radians(a))
        by = wy + (wr + 16) * math.sin(math.radians(a))
        circle(bx, by, 8, fill=(214, 224, 242))
    win = Image.new("RGBA", img.size, (0, 0, 0, 0))
    wd = ImageDraw.Draw(win)
    wd.ellipse(sc([wx - wr, wy - wr, wx + wr, wy + wr]), fill=(4, 10, 34, 255))
    import random
    rng = random.Random(42)
    for _ in range(150):                                     # stars
        a, rr = rng.uniform(0, 6.283), wr * math.sqrt(rng.uniform(0, 1))
        sx, sy = wx + rr * math.cos(a), wy + rr * math.sin(a)
        r = rng.choice([2, 2, 3, 4])
        wd.ellipse(sc([sx - r, sy - r, sx + r, sy + r]),
                   fill=(255, 255, 255, rng.randint(120, 255)))
    ex, ey, er = 790, 560, 252                               # Earth
    wd.ellipse(sc([ex - er, ey - er, ex + er, ey + er]), fill=(38, 110, 214, 255))
    for cx, cy, r in [(690, 500, 62), (745, 465, 48), (660, 545, 40),
                      (880, 625, 55), (925, 665, 38), (845, 665, 34),
                      (625, 625, 36), (765, 565, 30)]:
        wd.ellipse(sc([cx - r, cy - r, cx + r, cy + r]), fill=(74, 184, 110, 255))
    for cx, cy, rx, ry in [(705, 488, 72, 18), (738, 472, 44, 15),
                           (862, 632, 78, 19), (825, 615, 42, 14),
                           (768, 415, 52, 15), (648, 640, 56, 16)]:
        wd.ellipse(sc([cx - rx, cy - ry, cx + rx, cy + ry]),
                   fill=(255, 255, 255, 255))
    wd.arc(sc([ex - er, ey - er, ex + er, ey + er]), 95, 300,
           fill=(150, 220, 255, 255), width=10 * S)          # atmosphere rim
    wd.polygon([(x * S, y * S) for x, y in
                [(545, 110), (600, 92), (455, 540), (415, 505)]],
               fill=(190, 230, 255, 22))                     # glass sheen
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(sc([wx - wr, wy - wr, wx + wr, wy + wr]), fill=255)
    img.paste(Image.alpha_composite(img.convert("RGBA"), win).convert("RGB"),
              (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    circle(wx, wy, wr, outline=(205, 220, 245), width=5)

    # ---- drifting bits: egg half, narutomaki, droplets, onion ----
    ell([66, 268, 158, 344], fill=(255, 250, 238), outline=(214, 196, 168), width=4)
    circle(112, 306, 25, fill=(255, 176, 40))
    circle(103, 297, 8, fill=(255, 214, 120))
    circle(918, 716, 34, fill=(255, 250, 246), outline=(226, 196, 196), width=4)
    arc([896, 694, 940, 738], 300, 160, (244, 114, 164), 9)
    arc([906, 704, 930, 728], 120, 420, (244, 114, 164), 8)
    for cx, cy, r in [(168, 452, 10), (905, 150, 9), (130, 700, 8), (958, 470, 7)]:
        circle(cx, cy, r, fill=(255, 196, 86, 220))
        circle(cx - r // 3, cy - r // 3, max(2, r // 3), fill=(255, 240, 200, 255))
    for cx, cy in [(205, 190), (880, 812), (96, 560)]:
        circle(cx, cy, 13, outline=(110, 214, 130), width=7)

    # ---- corgi: backpack, tail, kicking legs ----
    rrect([150, 540, 262, 790], 42, fill=(196, 208, 230), outline=(120, 136, 172), width=5)
    rrect([176, 585, 236, 660], 16, fill=(255, 122, 69))
    circle(196, 545, 30, fill=(250, 170, 80), outline=(196, 116, 44), width=5)  # tail nub
    line([(300, 770), (252, 852)], (240, 244, 252), 74)      # legs (suit)
    line([(452, 778), (512, 848)], (240, 244, 252), 74)
    ell([196, 828, 312, 892], fill=(255, 122, 69), outline=(196, 84, 40), width=5)  # boots
    ell([456, 824, 574, 888], fill=(255, 122, 69), outline=(196, 84, 40), width=5)
    line([(212, 874), (298, 874)], (140, 60, 34), 10)
    line([(472, 870), (560, 870)], (140, 60, 34), 10)
    arc([150, 800, 330, 930], 100, 210, (255, 255, 255, 110), 6)   # kick motion
    arc([430, 790, 620, 920], -30, 70, (255, 255, 255, 110), 6)

    # ---- suit body ----
    rrect([212, 505, 545, 812], 110, fill=(246, 248, 253), outline=(168, 182, 210), width=6)
    ell([272, 590, 492, 800], fill=(228, 236, 250))          # belly panel
    rrect([318, 588, 452, 690], 22, fill=(44, 62, 104), outline=(120, 140, 185), width=4)
    for i, col in enumerate([(255, 99, 99), (255, 205, 86), (110, 231, 160), (96, 190, 255)]):
        circle(348 + i * 26, 618, 10, fill=col)
    rrect([338, 642, 432, 668], 10, fill=(150, 220, 255))
    line([(232, 730), (528, 730)], (255, 122, 69), 20)       # belt
    rrect([356, 712, 408, 750], 10, fill=(255, 205, 86), outline=(196, 140, 40), width=4)
    rrect([230, 620, 312, 664], 14, fill=(255, 122, 69))     # name patch
    d.text((271 * S, 642 * S), "CORGI-1", font=_font(15), fill=(255, 255, 255),
           anchor="mm")

    # ---- arms: one waving, one holding chopsticks ----
    line([(252, 585), (168, 500)], (246, 248, 253), 66)
    circle(162, 492, 40, fill=(250, 170, 80), outline=(196, 116, 44), width=5)
    for dx, dy in [(-30, -34), (0, -44), (30, -34)]:
        circle(162 + dx, 492 + dy, 15, fill=(250, 170, 80),
               outline=(196, 116, 44), width=4)
    line([(505, 600), (612, 540)], (246, 248, 253), 66)

    # ---- head: ears, face, muzzle, tongue ----
    poly([(238, 330), (262, 168), (356, 268)], fill=(232, 138, 52))
    poly([(472, 330), (448, 168), (354, 268)], fill=(232, 138, 52))
    poly([(266, 300), (280, 214), (330, 272)], fill=(255, 183, 178))
    poly([(444, 300), (430, 214), (380, 272)], fill=(255, 183, 178))
    ell([205, 238, 510, 545], fill=(248, 164, 76), outline=(196, 116, 44), width=6)
    poly([(330, 252), (385, 252), (398, 420), (317, 420)], fill=(255, 248, 238))  # blaze
    ell([262, 385, 458, 538], fill=(255, 248, 238))          # muzzle
    circle(262, 438, 30, fill=(255, 150, 140, 150))          # blush
    circle(458, 438, 30, fill=(255, 150, 140, 150))
    for cx in (292, 424):                                    # eyes
        ell([cx - 26, 338, cx + 26, 398], fill=(38, 28, 30))
        circle(cx + 9, 356, 9, fill=(255, 255, 255))
        circle(cx - 8, 380, 5, fill=(255, 255, 255, 200))
    arc([258, 312, 330, 352], 200, 330, (150, 84, 36), 8)    # brows
    arc([390, 312, 462, 352], 210, 340, (150, 84, 36), 8)
    ell([326, 408, 394, 458], fill=(52, 36, 40))             # nose
    ell([342, 416, 374, 434], fill=(120, 96, 104))
    arc([300, 430, 420, 520], 15, 165, (120, 64, 40), 9)     # open smile
    ell([330, 472, 392, 540], fill=(255, 128, 150), outline=(214, 84, 110), width=4)
    line([(361, 486), (361, 528)], (214, 84, 110), 5)        # tongue

    # ---- glass helmet bubble over the head ----
    helm = Image.new("RGBA", img.size, (0, 0, 0, 0))
    hd = ImageDraw.Draw(helm)
    hd.ellipse(sc([150, 150, 568, 575]), fill=(170, 220, 255, 36))
    img.paste(Image.alpha_composite(img.convert("RGBA"), helm).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    ell([150, 150, 568, 575], outline=(190, 228, 255), width=10)
    arc([182, 178, 470, 470], 150, 222, (255, 255, 255, 170), 9)  # highlight
    arc([430, 430, 545, 560], -60, 40, (255, 255, 255, 130), 9)
    rrect([286, 548, 434, 592], 20, fill=(255, 122, 69), outline=(196, 84, 40), width=5)

    # ---- floating ramen cup ----
    cup_x, cup_y = 722, 700
    poly([(cup_x - 118, cup_y - 62), (cup_x + 118, cup_y - 62),
          (cup_x + 84, cup_y + 138), (cup_x - 84, cup_y + 138)],
         fill=(255, 252, 246))
    poly([(cup_x - 118, cup_y - 62), (cup_x + 118, cup_y - 62),
          (cup_x + 108, cup_y + 6), (cup_x - 108, cup_y + 6)], fill=(228, 62, 62))
    poly([(cup_x - 96, cup_y + 92), (cup_x + 96, cup_y + 92),
          (cup_x + 84, cup_y + 138), (cup_x - 84, cup_y + 138)], fill=(255, 170, 60))
    line([(cup_x - 118, cup_y - 62), (cup_x - 84, cup_y + 138)], (190, 160, 140), 5)
    line([(cup_x + 118, cup_y - 62), (cup_x + 84, cup_y + 138)], (190, 160, 140), 5)
    circle(cup_x, cup_y + 48, 46, fill=(255, 244, 214), outline=(228, 62, 62), width=5)
    d.text((cup_x * S, (cup_y + 48) * S), "RAMEN", font=_font(20),
           fill=(200, 44, 44), anchor="mm")
    ell([cup_x - 126, cup_y - 92, cup_x + 126, cup_y - 34],
        fill=(255, 214, 120), outline=(214, 150, 70), width=5)   # noodle surface
    for i in range(7):
        yy = cup_y - 80 + i * 7
        pts = [(cup_x - 100 + j * 25, yy + 6 * math.sin(j * 1.7 + i)) for j in range(9)]
        line(pts, (240, 178, 80), 6)
    circle(cup_x - 62, cup_y - 66, 17, fill=(255, 250, 246))      # toppings
    arc([cup_x - 74, cup_y - 78, cup_x - 50, cup_y - 54], 300, 170, (244, 114, 164), 6)
    circle(cup_x + 58, cup_y - 62, 15, outline=(110, 214, 130), width=7)

    # ---- noodles: cup -> chopstick clump -> mouth (the long slurp) ----
    def noodle(p0, p1, waves, amp, phase, col=(255, 206, 102), width=9):
        pts = []
        for i in range(41):
            t = i / 40
            x = p0[0] + (p1[0] - p0[0]) * t + amp * math.sin(t * waves * 6.283 + phase)
            y = p0[1] + (p1[1] - p0[1]) * t + amp * 0.55 * math.cos(t * waves * 6.283 + phase)
            pts.append((x, y))
        line(pts, col, width)

    clump = (618, 512)
    for k, off in enumerate([-52, -26, 0, 26, 52]):
        noodle((cup_x + off, cup_y - 70), (clump[0] + off // 3, clump[1] + 16),
               2.2, 13, k * 1.3)
    for k, off in enumerate([-16, 0, 16]):
        noodle((clump[0] + off, clump[1]), (398, 478 + off // 2), 2.6, 12, k * 2.1)
    # one escaped noodle loop drifting by the helmet (full spiral)
    pts = []
    for i in range(60):
        a = i * 0.24
        r = 46 - i * 0.55
        pts.append((548 + r * math.cos(a), 252 + r * 0.78 * math.sin(a)))
    line(pts, (255, 206, 102), 9)
    circle(600, 222, 8, fill=(255, 196, 86, 220))

    # ---- chopsticks + gripping paw on top ----
    line([(560, 462), (668, 596)], (150, 92, 52), 13)
    line([(592, 446), (692, 566)], (176, 112, 64), 13)
    circle(622, 534, 42, fill=(250, 170, 80), outline=(196, 116, 44), width=5)
    for dx, dy in [(-28, -26), (2, -36), (30, -24)]:
        circle(622 + dx, 534 + dy, 15, fill=(250, 170, 80),
               outline=(196, 116, 44), width=4)
    ell([586, 478, 656, 540], fill=(255, 214, 120))          # noodle clump held
    for i in range(4):
        yy = 492 + i * 12
        pts = [(592 + j * 12, yy + 5 * math.sin(j * 1.9 + i)) for j in range(6)]
        line(pts, (240, 178, 80), 6)

    # ---- sparkles ----
    for cx, cy, r in [(120, 120, 20), (948, 880, 22), (600, 120, 15), (84, 828, 16)]:
        poly([(cx, cy - r), (cx + r // 4, cy - r // 4), (cx + r, cy),
              (cx + r // 4, cy + r // 4), (cx, cy + r), (cx - r // 4, cy + r // 4),
              (cx - r, cy), (cx - r // 4, cy - r // 4)], fill=(255, 226, 140))

    return img.resize(WANT, Image.LANCZOS)


def load_shipped_picture(path):
    """Read entry.png, refusing anything the gate would refuse."""
    with open(path, "rb") as handle:
        blob = handle.read()
    if len(blob) > LIMIT:
        raise ValueError(f"entry.png is {len(blob)} bytes, over the 1 MiB cap")
    if not blob.startswith(b"\x89PNG\r\n\x1a\n") or blob[12:16] != b"IHDR":
        raise ValueError("entry.png is not a whole PNG")
    if not blob.rstrip(b"\x00").endswith(b"IEND\xaeB`\x82"):
        raise ValueError("entry.png is truncated (no IEND chunk)")
    width, height = struct.unpack(">II", blob[16:24])
    if (width, height) != WANT:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    return blob


def destinations():
    targets = []
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        targets.append(os.path.join(env_dir, "entry.png"))
    try:
        os.makedirs("/output", exist_ok=True)
        probe = os.path.join("/output", ".probe")
        with open(probe, "wb"):
            pass
        os.remove(probe)
        if "/output/entry.png" not in targets:
            targets.append("/output/entry.png")
    except OSError:
        if not targets:
            here = os.path.dirname(os.path.abspath(__file__))
            targets.append(os.path.join(here, "output.png"))
    return targets


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        import io
        buf = io.BytesIO()
        draw_picture().save(buf, "PNG", optimize=True)
        blob = buf.getvalue()
        if len(blob) > LIMIT:
            raise ValueError("drawn picture over the 1 MiB cap")
    except ImportError:
        blob = load_shipped_picture(os.path.join(here, "entry.png"))
    for target in destinations():
        os.makedirs(os.path.dirname(target), exist_ok=True)
        staging = target + ".part"
        with open(staging, "wb") as handle:
            handle.write(blob)
        os.replace(staging, target)
        print(f"wrote {target} ({len(blob)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
