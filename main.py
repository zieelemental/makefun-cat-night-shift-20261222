#!/usr/bin/env python3
"""
One square picture: a cat working the night shift as a convenience-store cashier.

Design choices (the joke must land in a single glance):
- One hero, dead centre: a big-faced orange tabby behind the checkout counter,
  wearing a tiny teal staff vest with a "MOCHI" name tag. Half-lidded eyes,
  flat mouth, one ear flopped, eye-bags: a tired professional, not a pet.
- One concrete comic action: its paw rests on the barcode scanner, mid-BEEP,
  over a single can of tuna, while an absurdly long receipt curls out of the
  till. It has clearly done this ten thousand times.
- The setting reads instantly around it: stocked snack shelves, a glowing
  drinks fridge, a dark blue night window with a moon and a neon OPEN sign,
  and a wall clock whose hands sit exactly on 3 a.m.
- Warm interior light (cream wall, hanging lamps, amber glow) against the
  cold blue night outside the window sells "3 a.m." without any caption.
- Flat illustration shapes only, drawn at 2x and downscaled for clean edges.
  Fully deterministic: no randomness, no network, no external assets.
"""

import os

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor; everything is authored in 1024-space
W = H = 1024

# --- palette -------------------------------------------------------------
INK = (43, 36, 56)          # soft near-black plum, used for outlines
WALL = (250, 231, 196)      # warm cream interior wall
WALL_D = (243, 214, 166)
TEAL = (23, 128, 130)       # staff-vest / counter teal
TEAL_D = (16, 96, 101)
TEAL_L = (64, 170, 168)
NIGHT = (24, 38, 84)        # window night blue
NIGHT_D = (15, 24, 58)
MOON = (255, 240, 190)
ORANGE = (244, 158, 76)     # tabby fur
ORANGE_D = (214, 116, 48)
CREAM = (255, 243, 222)     # muzzle / belly
PINK = (242, 140, 150)
RED = (224, 72, 72)
YELLOW = (250, 197, 66)
GREEN = (96, 184, 110)
PURPLE = (140, 110, 200)
BLUE = (84, 150, 220)
WHITE = (255, 252, 246)
GREY = (120, 124, 140)
DARK = (52, 54, 72)


def font(size, bold=True):
    """DejaVu if present (it ships with most Linux images), else PIL default."""
    names = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        if bold
        else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for path in names:
        try:
            return ImageFont.truetype(path, size * SS)
        except OSError:
            pass
    try:
        return ImageFont.load_default(size=size * SS)
    except TypeError:
        return ImageFont.load_default()


class D:
    """Thin wrapper: author in 1024-space, draw at supersampled size."""

    def __init__(self, draw):
        self.d = draw

    @staticmethod
    def _box(b):
        return [v * SS for v in b]

    @staticmethod
    def _pts(p):
        return [(x * SS, y * SS) for x, y in p]

    def rect(self, b, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.rectangle(self._box(b), **kw)

    def rr(self, b, r, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.rounded_rectangle(self._box(b), radius=r * SS, **kw)

    def ell(self, b, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.ellipse(self._box(b), **kw)

    def poly(self, p, **kw):
        if "width" in kw:
            kw["width"] *= SS
        self.d.polygon(self._pts(p), **kw)

    def line(self, p, fill, width=4, joint=None):
        self.d.line(self._pts(p), fill=fill, width=width * SS, joint=joint)

    def arc(self, b, start, end, fill, width=4):
        self.d.arc(self._box(b), start, end, fill=fill, width=width * SS)

    def pieslice(self, b, start, end, **kw):
        self.d.pieslice(self._box(b), start, end, **kw)

    def text(self, xy, s, size, fill, bold=True, anchor="mm"):
        self.d.text(
            (xy[0] * SS, xy[1] * SS), s, font=font(size, bold),
            fill=fill, anchor=anchor,
        )


def snack_packet(d, x, y, w, h, colour, stripe):
    """One little packet/bottle on a shelf: body, label band, highlight."""
    d.rr([x, y, x + w, y + h], 7, fill=colour, outline=INK, width=3)
    d.rect([x + 3, y + h * 0.38, x + w - 3, y + h * 0.68], fill=stripe)
    d.ell([x + w * 0.30, y + h * 0.42, x + w * 0.70, y + h * 0.64], fill=WHITE)
    d.rect([x + 6, y + 6, x + 12, y + h - 8], fill=(255, 255, 255))


def draw_scene():
    img = Image.new("RGB", (W * SS, H * SS), WALL)
    d = D(ImageDraw.Draw(img, "RGBA"))

    # ---- wall: warm cream with a teal band and hanging lamps ------------
    d.rect([0, 0, W, H], fill=WALL)
    d.rect([0, 0, W, 86], fill=TEAL_D)
    d.rect([0, 86, W, 98], fill=YELLOW)
    # shop sign in the ceiling band: names the store in one glance
    d.rr([322, 12, 702, 74], 16, fill=(255, 248, 232), outline=INK, width=5)
    d.ell([344, 34, 370, 60], fill=ORANGE, outline=INK, width=3)  # paw-print logo
    for px, py in [(340, 30), (357, 24), (374, 30)]:
        d.ell([px - 7, py - 7, px + 7, py + 7], fill=ORANGE, outline=INK, width=3)
    d.text((540, 45), "NIGHT MART", 38, TEAL_D)
    for lx in (190, 512, 834):
        d.line([(lx, 86), (lx, 140)], INK, 5)
        d.poly([(lx - 52, 186), (lx + 52, 186), (lx + 26, 138), (lx - 26, 138)],
               fill=RED, outline=INK, width=4)
        d.ell([lx - 16, 178, lx + 16, 202], fill=(255, 226, 140))
        # soft pool of lamplight
        d.ell([lx - 150, 170, lx + 150, 430], fill=(255, 214, 120, 42))

    # ---- night window (left): moon, stars, neon OPEN -------------------
    d.rr([36, 150, 300, 470], 18, fill=NIGHT, outline=INK, width=6)
    d.rect([36, 300, 300, 310], fill=INK)
    d.rect([162, 150, 172, 470], fill=INK)
    # moon + crescent shadow
    d.ell([62, 178, 138, 254], fill=MOON)
    d.ell([92, 168, 156, 240], fill=NIGHT)
    for sx, sy, r in [(210, 200, 5), (258, 248, 4), (196, 262, 3),
                      (84, 340, 4), (238, 352, 5), (120, 412, 3), (262, 420, 3)]:
        d.ell([sx - r, sy - r, sx + r, sy + r], fill=(255, 246, 200))
        d.line([(sx - r * 2.4, sy), (sx + r * 2.4, sy)], (255, 246, 200, 160), 2)
        d.line([(sx, sy - r * 2.4), (sx, sy + r * 2.4)], (255, 246, 200, 160), 2)
    # distant rooftops
    d.poly([(40, 470), (40, 430), (96, 430), (96, 408), (150, 408),
            (150, 438), (214, 438), (214, 416), (296, 416), (296, 470)],
           fill=NIGHT_D)
    for wx, wy in [(112, 424), (232, 430), (262, 446), (66, 448)]:
        d.rect([wx, wy, wx + 12, wy + 14], fill=(255, 214, 120))
    # neon OPEN sign hanging in the window
    d.line([(120, 310), (140, 336)], INK, 3)
    d.line([(216, 310), (196, 336)], INK, 3)
    d.rr([104, 334, 232, 398], 30, fill=(20, 20, 44), outline=(255, 110, 160), width=5)
    d.text((168, 368), "OPEN", 40, (255, 150, 190))

    # ---- wall clock: exactly 3 a.m. --------------------------------------
    cx, cy, cr = 512, 212, 66
    d.ell([cx - cr - 8, cy - cr - 8, cx + cr + 8, cy + cr + 8],
          fill=RED, outline=INK, width=5)
    d.ell([cx - cr, cy - cr, cx + cr, cy + cr], fill=WHITE)
    for ang in range(0, 360, 30):
        import math
        x1 = cx + (cr - 14) * math.sin(math.radians(ang))
        y1 = cy - (cr - 14) * math.cos(math.radians(ang))
        x2 = cx + (cr - 4) * math.sin(math.radians(ang))
        y2 = cy - (cr - 4) * math.cos(math.radians(ang))
        d.line([(x1, y1), (x2, y2)], INK, 5 if ang % 90 == 0 else 3)
    d.line([(cx, cy), (cx + 38, cy)], INK, 11)          # hour hand -> 3
    d.line([(cx, cy), (cx, cy - 52)], INK, 8)           # minute hand -> 12
    d.ell([cx - 9, cy - 9, cx + 9, cy + 9], fill=RED, outline=INK, width=3)

    # ---- snack shelves (right) -------------------------------------------
    d.rr([664, 150, 988, 566], 14, fill=(255, 250, 238), outline=INK, width=6)
    d.rr([664, 150, 988, 196], 14, fill=TEAL, outline=INK, width=5)
    d.text((826, 174), "SNACKS", 34, WHITE)
    packet_rows = [
        (214, [(RED, YELLOW), (YELLOW, RED), (GREEN, WHITE),
               (PURPLE, YELLOW), (BLUE, WHITE)]),
        (340, [(BLUE, YELLOW), (PURPLE, WHITE), (RED, WHITE),
               (GREEN, YELLOW), (YELLOW, PURPLE)]),
        (466, [(GREEN, RED), (RED, WHITE), (YELLOW, TEAL),
               (BLUE, PINK), (PURPLE, WHITE)]),
    ]
    for shelf_y, packets in packet_rows:
        for i, (colour, stripe) in enumerate(packets):
            snack_packet(d, 686 + i * 60, shelf_y, 48, 86, colour, stripe)
        d.rect([672, shelf_y + 92, 980, shelf_y + 104], fill=TEAL_D, outline=INK, width=3)
        # little price tags
        for i in range(5):
            tx = 692 + i * 60
            d.rr([tx, shelf_y + 106, tx + 36, shelf_y + 122], 3,
                 fill=YELLOW, outline=INK, width=2)

    # ---- glowing drinks fridge (far left, below window) ------------------
    d.rr([36, 492, 236, 760], 16, fill=(196, 232, 240), outline=INK, width=6)
    d.rr([52, 512, 220, 712], 10, fill=(226, 246, 252), outline=TEAL_D, width=4)
    bottle_colours = [RED, GREEN, BLUE, YELLOW, PURPLE, TEAL_L]
    for row, by in enumerate((532, 606)):
        for i in range(4):
            bx = 68 + i * 40
            col = bottle_colours[(row * 4 + i) % len(bottle_colours)]
            d.rr([bx, by + 14, bx + 28, by + 62], 8, fill=col, outline=INK, width=3)
            d.rect([bx + 9, by, bx + 19, by + 16], fill=col, outline=INK, width=3)
            d.rect([bx + 4, by + 34, bx + 24, by + 48], fill=WHITE)
        d.rect([56, by + 64, 216, by + 72], fill=TEAL_D)
    d.line([(204, 560), (204, 650)], TEAL_D, 8)  # handle
    d.ell([52, 500, 220, 760], fill=(170, 225, 245, 46))  # cold glow

    # ---- floor strip behind the counter ----------------------------------
    d.rect([0, 760, W, H], fill=(232, 196, 150))
    for fx in range(0, W, 128):
        d.line([(fx, 760), (fx - 40, H)], (214, 172, 124), 4)

    # ================================================================
    # THE CAT — big head, tiny vest, deadpan veteran of the night shift
    # ================================================================
    hx, hy = 452, 452  # head centre

    # (the tail drapes over the counter front, drawn with the counter below)

    # body in a teal staff vest over a cream belly
    d.rr([336, 584, 572, 820], 90, fill=ORANGE, outline=INK, width=6)
    d.ell([392, 620, 520, 830], fill=CREAM)
    # vest: two teal panels + collar + buttons
    d.poly([(336, 640), (420, 600), (436, 820), (344, 820)], fill=TEAL, outline=INK, width=5)
    d.poly([(572, 640), (492, 600), (478, 820), (564, 820)], fill=TEAL, outline=INK, width=5)
    d.poly([(398, 596), (456, 652), (514, 596), (486, 574), (456, 606), (426, 574)],
           fill=TEAL_D, outline=INK, width=4)
    for by in (690, 744, 798):
        d.ell([446, by - 9, 466, by + 9], fill=YELLOW, outline=INK, width=3)
    # name tag: the concrete comic detail, worn with total indifference
    d.rr([338, 628, 438, 666], 8, fill=WHITE, outline=INK, width=4)
    d.ell([346, 638, 358, 650], fill=RED)
    d.text((398, 648), "MOCHI", 17, INK)

    # ears: left upright, right flopped with exhaustion
    d.poly([(hx - 168, hy - 96), (hx - 196, hy - 238), (hx - 52, hy - 168)],
           fill=ORANGE, outline=INK, width=6)
    d.poly([(hx - 152, hy - 118), (hx - 172, hy - 206), (hx - 82, hy - 156)], fill=PINK)
    d.poly([(hx + 60, hy - 172), (hx + 196, hy - 226), (hx + 190, hy - 108),
            (hx + 120, hy - 138)], fill=ORANGE, outline=INK, width=6)
    d.poly([(hx + 96, hy - 158), (hx + 176, hy - 202), (hx + 172, hy - 128)], fill=PINK)

    # head
    d.ell([hx - 196, hy - 172, hx + 196, hy + 176], fill=ORANGE, outline=INK, width=7)
    # forehead tabby stripes
    for sx, tilt in [(-66, -14), (0, 0), (66, 14)]:
        d.line([(hx + sx, hy - 168), (hx + sx + tilt, hy - 112)], ORANGE_D, 15)
    # cheek stripes
    for side in (-1, 1):
        for i, dy in enumerate((-6, 34)):
            d.line([(hx + side * 188, hy + dy),
                    (hx + side * (138 - i * 8), hy + dy + 12)], ORANGE_D, 11)
    # cream muzzle
    d.ell([hx - 108, hy + 44, hx + 108, hy + 168], fill=CREAM)

    # heavy-lidded deadpan eyes with eye-bags
    for side in (-1, 1):
        ex = hx + side * 82
        ey = hy - 8
        d.ell([ex - 40, ey - 34, ex + 40, ey + 38], fill=WHITE, outline=INK, width=5)
        d.ell([ex - 17, ey - 14, ex + 17, ey + 30], fill=INK)          # pupil, low & tired
        d.ell([ex - 6, ey - 6, ex + 8, ey + 8], fill=WHITE)            # glint
        # drooping upper lid: fur-coloured cap with a heavy lash line
        d.pieslice([ex - 44, ey - 40, ex + 44, ey + 40], 180, 360, fill=ORANGE)
        d.line([(ex - 42, ey - 2), (ex + 42, ey - 2)], INK, 8)
        d.arc([ex - 34, ey + 26, ex + 34, ey + 66], 15, 165, ORANGE_D, 5)  # eye-bag
    # unimpressed flat brows
    d.line([(hx - 126, hy - 66), (hx - 44, hy - 58)], ORANGE_D, 10)
    d.line([(hx + 44, hy - 58), (hx + 126, hy - 66)], ORANGE_D, 10)

    # nose + flat little mouth (the "next customer, please" face)
    d.poly([(hx - 20, hy + 66), (hx + 20, hy + 66), (hx, hy + 90)],
           fill=PINK, outline=INK, width=4)
    d.line([(hx, hy + 90), (hx, hy + 104)], INK, 5)
    d.line([(hx - 34, hy + 112), (hx + 34, hy + 112)], INK, 6)
    # whiskers
    for side in (-1, 1):
        for dy, tilt in [(58, -12), (84, 2), (110, 16)]:
            d.line([(hx + side * 96, hy + dy),
                    (hx + side * 216, hy + dy + tilt)], INK, 4)
    # blush of sheer endurance
    d.ell([hx - 168, hy + 66, hx - 104, hy + 104], fill=(246, 166, 130, 150))
    d.ell([hx + 104, hy + 66, hx + 168, hy + 104], fill=(246, 166, 130, 150))

    # ================================================================
    # COUNTER + TILL + SCANNER (foreground, anchors the joke)
    # ================================================================
    # counter body
    d.rr([64, 756, 960, 1006], 22, fill=TEAL, outline=INK, width=7)
    d.rr([64, 756, 960, 816], 22, fill=(255, 248, 232), outline=INK, width=6)
    for px in (150, 330, 510, 690):
        d.rr([px, 852, px + 140, 962], 14, fill=TEAL_D, outline=INK, width=4)
    # 24H badge on the counter front
    d.ell([442, 840, 582, 976], fill=YELLOW, outline=INK, width=6)
    d.text((512, 888), "24H", 46, INK)
    d.text((512, 934), "OPEN", 26, INK)
    # (no visible tail: behind the counter, where a professional keeps it)

    # left paw resting on the counter next to a huge coffee
    d.line([(356, 700), (286, 776)], ORANGE, 52, joint="curve")
    d.line([(356, 700), (286, 776)], INK, 56, joint="curve")
    d.line([(356, 700), (286, 776)], ORANGE, 44, joint="curve")
    d.ell([238, 752, 322, 812], fill=ORANGE, outline=INK, width=5)
    for tx in (262, 284, 306):
        d.line([(tx, 762), (tx, 784)], ORANGE_D, 5)
    # coffee cup with steam
    d.poly([(150, 716), (226, 716), (216, 798), (160, 798)], fill=WHITE, outline=INK, width=5)
    d.rect([146, 702, 230, 722], fill=RED, outline=INK, width=4)
    d.rect([156, 742, 220, 772], fill=TEAL)
    d.ell([176, 746, 200, 768], fill=WHITE)  # paw-print logo blob
    for sx in (176, 200):  # two short steam wisps, kept clear of the fridge art
        d.line([(sx, 694), (sx - 6, 678), (sx + 4, 664)],
               (170, 180, 195), 5, joint="curve")

    # till (right of the cat): screen, keys, endless receipt
    d.rr([716, 612, 924, 792], 18, fill=DARK, outline=INK, width=6)
    d.rr([736, 560, 904, 668], 14, fill=DARK, outline=INK, width=6)
    d.rr([750, 574, 890, 654], 8, fill=(168, 240, 200), outline=INK, width=4)
    d.text((820, 600), "3:00 AM", 28, (20, 80, 52))
    d.text((820, 636), "TOTAL $3.00", 20, (20, 80, 52))
    for row in range(3):
        for col in range(4):
            kx, ky = 742 + col * 44, 690 + row * 34
            d.rr([kx, ky, kx + 34, ky + 24], 6,
                 fill=YELLOW if (row, col) == (2, 3) else (226, 230, 240),
                 outline=INK, width=3)
    # the receipt that never ends, curling onto the counter
    d.poly([(896, 612), (928, 612), (938, 716), (918, 792), (872, 810),
            (840, 784), (874, 758), (898, 722)], fill=WHITE, outline=INK, width=4)
    for i, ry in enumerate(range(634, 742, 18)):
        d.line([(904, ry), (926 - (i % 2) * 8, ry)], GREY, 4)

    # scanner on the counter, glass glowing red
    d.rr([612, 736, 724, 800], 14, fill=DARK, outline=INK, width=6)
    d.rr([620, 712, 700, 752], 10, fill=(255, 120, 120), outline=INK, width=5)
    d.rr([630, 720, 690, 744], 6, fill=RED)

    # right arm: paw planted on the scanner, pure muscle memory
    d.line([(548, 688), (656, 718)], ORANGE, 52, joint="curve")
    d.line([(548, 688), (656, 718)], INK, 56, joint="curve")
    d.line([(548, 688), (656, 718)], ORANGE, 44, joint="curve")
    d.ell([638, 694, 726, 758], fill=ORANGE, outline=INK, width=5)
    for tx in (664, 688, 712):
        d.line([(tx, 706), (tx, 730)], ORANGE_D, 5)
    d.ell([666, 730, 702, 752], fill=PINK)  # toe bean pad

    # the one can of tuna, in front of the scanner, mid-BEEP
    d.rr([540, 700, 606, 776], 8, fill=BLUE, outline=INK, width=5)
    d.ell([540, 690, 606, 716], fill=(214, 222, 232), outline=INK, width=4)
    d.rect([540, 728, 606, 754], fill=WHITE)
    d.ell([556, 732, 586, 750], fill=BLUE)  # little fish label
    d.poly([(586, 734), (600, 741), (586, 748)], fill=BLUE)
    # red scan beams from the glass to the can + BEEP arcs above it
    for by in (722, 738, 754):
        d.line([(620, by), (608, by - 6)], (255, 60, 60, 210), 6)
    for r in (18, 32, 46):
        d.arc([573 - r, 694 - r, 573 + r, 694 + r], 205, 335, RED, 6)

    return img.resize((W, H), Image.LANCZOS)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    draw_scene().save(os.path.join(out_dir, "entry.png"), "PNG")


if __name__ == "__main__":
    main()
