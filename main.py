"""BOWL & BUBBLE, No. 331 -- draw the shopfront.

The shop sells hand-blown fishbowls, tiny aquariums and patient goldfish,
so the building is a giant fishbowl on a wooden cabinet stand: goldfish,
seaweed, a castle ornament and gravel inside the glass, the name on the
sign board above the rim and 331 on a brass plate over the door.

Draws at 3x and downscales to a 600x800 portrait PNG at
$OUTPUT_DIR/entry.png (default /output).
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 3  # supersampling factor
W, H = 600, 800

NAVY = (18, 60, 74)
TEAL_DARK = (11, 61, 74)
TEAL = (15, 118, 110)
CREAM = (255, 243, 214)
GOLD = (240, 178, 84)
CORAL = (244, 114, 82)
ORANGE = (249, 146, 44)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(coords):
    return [(sc(x), sc(y)) for x, y in coords]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, sc(size))
    return ImageFont.load_default(size=sc(size))


def fit_font(draw, text, max_width, start_size):
    size = start_size
    while size > 10:
        f = font(size)
        if draw.textlength(text, font=f) <= sc(max_width):
            return f
        size -= 2
    return font(size)


def lerp(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    w, h = size
    strip = Image.new("RGB", (1, h))
    for y in range(h):
        strip.putpixel((0, y), lerp(top, bottom, y / max(h - 1, 1)))
    return strip.resize((w, h))


def ellipse_points(cx, cy, rx, ry, a0=0, a1=360, n=160):
    return [
        (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
        for a in [a0 + (a1 - a0) * i / n for i in range(n + 1)]
    ]


def bowl_outline():
    """Fishbowl profile: a round bowl with a flattened opening at the top."""
    cx, cy, rx, ry, top = 300, 372, 228, 240, 158
    # half-width of the chord where the ellipse crosses y=top
    dx = rx * math.sqrt(1 - ((top - cy) / ry) ** 2)
    body = [(x, y) for x, y in ellipse_points(cx, cy, rx, ry, n=240) if y >= top]
    body.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
    # order from top-left, down around the bottom, to top-right
    left = [p for p in body if p[0] <= cx]
    right = [p for p in body if p[0] > cx]
    left.sort(key=lambda p: p[1])
    right.sort(key=lambda p: -p[1])
    return left + right, dx


def draw_fish(d, cx, cy, size, body, fin, flip=False):
    """A round goldfish: fan tail, plump body, fin, eye and a smile."""
    f = -1 if flip else 1
    # tail fan
    tail = [
        (cx - f * size * 0.72, cy),
        (cx - f * size * 1.45, cy - size * 0.78),
        (cx - f * size * 1.22, cy - size * 0.18),
        (cx - f * size * 1.48, cy + size * 0.62),
        (cx - f * size * 0.72, cy + size * 0.34),
    ]
    d.polygon(pts(tail), fill=fin, outline=NAVY, width=sc(3))
    # body
    d.ellipse(
        box(cx - size, cy - size * 0.72, cx + size, cy + size * 0.72),
        fill=body, outline=NAVY, width=sc(3),
    )
    # belly highlight
    d.ellipse(
        box(cx - size * 0.55, cy + size * 0.08, cx + size * 0.72, cy + size * 0.58),
        fill=lerp(body, (255, 255, 255), 0.35),
    )
    # stripes
    for off in (-0.38, -0.05):
        x = cx + f * size * off
        d.arc(
            box(x - size * 0.34, cy - size * 0.66, x + size * 0.34, cy + size * 0.66),
            start=300 if f > 0 else 120, end=60 if f > 0 else 240,
            fill=fin, width=sc(5),
        )
    # side fin
    fin_pts = [
        (cx - f * size * 0.08, cy + size * 0.05),
        (cx - f * size * 0.62, cy + size * 0.52),
        (cx + f * size * 0.18, cy + size * 0.48),
    ]
    d.polygon(pts(fin_pts), fill=fin, outline=NAVY, width=sc(2))
    # eye + smile
    ex, ey = cx + f * size * 0.52, cy - size * 0.22
    d.ellipse(box(ex - 9, ey - 9, ex + 9, ey + 9), fill=(255, 255, 255), outline=NAVY, width=sc(2))
    d.ellipse(box(ex - 4, ey - 4, ex + 4, ey + 4), fill=NAVY)
    d.ellipse(box(ex + 1, ey - 5, ex + 5, ey - 1), fill=(255, 255, 255))
    mx = cx + f * size * 0.86
    d.arc(box(mx - 10, cy - 2, mx + 10, cy + 16),
          start=20 if f > 0 else 110, end=110 if f > 0 else 200,
          fill=NAVY, width=sc(3))
    # cheek
    chx = cx + f * size * 0.38
    d.ellipse(box(chx - 10, cy + 6, chx + 10, cy + 20), fill=(250, 160, 140))


def draw_seaweed(d, x, base_y, height, colour, phase):
    wave = [
        (x + 13 * math.sin(phase + t * 5.2), base_y - height * t)
        for t in [i / 40 for i in range(41)]
    ]
    d.line(pts(wave), fill=colour, width=sc(11), joint="curve")
    d.line(pts(wave), fill=lerp(colour, (255, 255, 255), 0.25), width=sc(4), joint="curve")


def draw_cat(d, cx, base_y):
    """A small cat sitting on the pavement, watching the fish."""
    fur, dark = (58, 62, 84), (38, 41, 58)
    # tail curling round the front
    tail = [(cx + 34, base_y - 6), (cx + 58, base_y - 14), (cx + 62, base_y - 40),
            (cx + 48, base_y - 58)]
    d.line(pts(tail), fill=fur, width=sc(13), joint="curve")
    d.ellipse(box(cx + 40, base_y - 66, cx + 58, base_y - 50), fill=dark)
    # body
    d.ellipse(box(cx - 34, base_y - 78, cx + 36, base_y + 2), fill=fur, outline=dark, width=sc(3))
    d.ellipse(box(cx - 16, base_y - 52, cx + 18, base_y - 2), fill=lerp(fur, (255, 255, 255), 0.22))
    # front legs + paws
    for lx in (cx - 14, cx + 6):
        d.rounded_rectangle(box(lx, base_y - 44, lx + 13, base_y), radius=sc(6),
                            fill=fur, outline=dark, width=sc(2))
    # head, tilted up toward the bowl
    hx, hy = cx - 4, base_y - 98
    for ex in (hx - 24, hx + 12):
        d.polygon(pts([(ex, hy - 14), (ex + 6, hy - 38), (ex + 18, hy - 16)]),
                  fill=fur, outline=dark, width=sc(2))
        d.polygon(pts([(ex + 5, hy - 18), (ex + 8, hy - 30), (ex + 14, hy - 18)]),
                  fill=(244, 160, 170))
    d.ellipse(box(hx - 30, hy - 30, hx + 30, hy + 28), fill=fur, outline=dark, width=sc(3))
    # eyes looking up-left, nose, whiskers
    for ex in (hx - 16, hx + 8):
        d.ellipse(box(ex, hy - 14, ex + 11, hy - 1), fill=(255, 255, 255))
        d.ellipse(box(ex + 1, hy - 14, ex + 8, hy - 6), fill=dark)
    d.polygon(pts([(hx - 6, hy + 8), (hx + 3, hy + 8), (hx - 1, hy + 14)]), fill=(244, 130, 150))
    for i, dy in enumerate((-2, 4, 10)):
        d.line(pts([(hx - 14, hy + 8 + dy), (hx - 40, hy + 2 + dy * 2)]), fill=CREAM, width=sc(2))
        d.line(pts([(hx + 10, hy + 8 + dy), (hx + 36, hy + 2 + dy * 2)]), fill=CREAM, width=sc(2))


def main():
    rng = random.Random(331)
    img = Image.new("RGB", (sc(W), sc(H)))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- sky -------------------------------------------------------------
    img.paste(vertical_gradient((sc(W), sc(712)), (23, 69, 107), (247, 200, 115)), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    # low sun + glow behind the bowl
    d.ellipse(box(28, 96, 196, 264), fill=(255, 214, 130, 90))
    d.ellipse(box(52, 120, 172, 240), fill=(255, 226, 156))
    # clouds
    for cx, cy, s in ((92, 74, 1.0), (500, 66, 0.85), (528, 300, 0.7), (66, 352, 0.65)):
        for ox, oy, r in ((-38, 6, 26), (0, -8, 34), (38, 6, 26), (0, 10, 30)):
            d.ellipse(box(cx + (ox - r) * s, cy + (oy - r * 0.62) * s,
                          cx + (ox + r) * s, cy + (oy + r * 0.62) * s),
                      fill=(255, 240, 214, 235))
    # stray bubbles drifting up from the shop
    for _ in range(26):
        x, y, r = rng.uniform(18, 582), rng.uniform(130, 660), rng.uniform(3, 10)
        if 70 < x < 530 and 150 < y < 620:
            continue
        d.ellipse(box(x - r, y - r, x + r, y + r), outline=(255, 255, 255, 170), width=sc(2))
        d.ellipse(box(x - r * 0.45, y - r * 0.55, x - r * 0.1, y - r * 0.2),
                  fill=(255, 255, 255, 200))

    # ---- pavement --------------------------------------------------------
    d.rectangle(box(0, 700, W, H), fill=(196, 164, 138))
    d.rectangle(box(0, 700, W, 716), fill=(222, 190, 158))
    d.line(pts([(0, 700), (W, 700)]), fill=NAVY, width=sc(3))
    for i, x in enumerate(range(-60, 680, 92)):
        d.line(pts([(x, 716), (x - 34, H)]), fill=(168, 136, 112), width=sc(3))
    d.line(pts([(0, 756), (W, 756)]), fill=(168, 136, 112), width=sc(3))
    # puddle catching the light
    d.ellipse(box(38, 742, 196, 778), fill=(126, 199, 210), outline=(90, 150, 168), width=sc(2))
    d.ellipse(box(58, 750, 150, 766), fill=(178, 228, 236))
    d.ellipse(box(430, 758, 548, 786), fill=(126, 199, 210), outline=(90, 150, 168), width=sc(2))
    d.ellipse(box(452, 764, 522, 778), fill=(178, 228, 236))
    # shadow under the shop
    d.ellipse(box(66, 686, 534, 730), fill=(90, 60, 50, 110))

    # ---- the fishbowl ----------------------------------------------------
    outline, rim_dx = bowl_outline()
    bowl_mask = Image.new("L", (sc(W), sc(H)), 0)
    ImageDraw.Draw(bowl_mask).polygon(pts(outline), fill=255)

    water = vertical_gradient((sc(W), sc(H)), (64, 190, 205), (18, 105, 160))
    water_mask = Image.new("L", (sc(W), sc(H)), 0)
    wm = ImageDraw.Draw(water_mask)
    wave_top = [(x, 210 + 7 * math.sin(x / 46)) for x in range(60, 545, 8)]
    wm.polygon(pts(wave_top + [(545, 640), (60, 640)]), fill=255)
    from PIL import ImageChops
    water_mask = ImageChops.multiply(water_mask, bowl_mask)
    # pale air above the waterline
    img.paste(Image.new("RGB", (sc(W), sc(H)), (214, 240, 240)), (0, 0), bowl_mask)
    img.paste(water, (0, 0), water_mask)
    d = ImageDraw.Draw(img, "RGBA")
    # light rays in the water
    for x in (150, 250, 360, 450):
        d.polygon(pts([(x, 226), (x + 44, 226), (x + 96, 560), (x + 30, 560)]),
                  fill=(255, 255, 255, 34))
    # clip everything inside the glass from here to the rim
    glass = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    g = ImageDraw.Draw(glass)

    # seaweed
    draw_seaweed(g, 138, 556, 250, (34, 150, 92), 0.4)
    draw_seaweed(g, 168, 560, 196, (52, 178, 110), 2.1)
    draw_seaweed(g, 462, 556, 238, (34, 150, 92), 1.2)
    draw_seaweed(g, 434, 560, 168, (88, 196, 120), 3.4)
    # little castle ornament
    cx0, cy0 = 392, 556
    g.rectangle(box(cx0, cy0 - 74, cx0 + 76, cy0), fill=(246, 183, 196), outline=NAVY, width=sc(3))
    for tx in (cx0 - 8, cx0 + 58):
        g.rectangle(box(tx, cy0 - 108, tx + 26, cy0), fill=(240, 160, 182),
                    outline=NAVY, width=sc(3))
        g.polygon(pts([(tx - 5, cy0 - 108), (tx + 13, cy0 - 138), (tx + 31, cy0 - 108)]),
                  fill=CORAL, outline=NAVY, width=sc(3))
    g.polygon(pts([(cx0 + 8, cy0 - 74), (cx0 + 38, cy0 - 104), (cx0 + 68, cy0 - 74)]),
              fill=CORAL, outline=NAVY, width=sc(3))
    g.pieslice(box(cx0 + 24, cy0 - 52, cx0 + 52, cy0 - 4), 180, 360, fill=TEAL_DARK)
    g.rectangle(box(cx0 + 24, cy0 - 28, cx0 + 52, cy0), fill=TEAL_DARK)
    g.ellipse(box(cx0 + 31, cy0 - 68, cx0 + 45, cy0 - 54), fill=(255, 226, 156), outline=NAVY, width=sc(2))
    # treasure chest, left, sitting proud of the gravel
    g.rounded_rectangle(box(156, 478, 230, 534), radius=sc(8), fill=(146, 96, 56),
                        outline=NAVY, width=sc(3))
    g.pieslice(box(156, 452, 230, 506), 180, 360, fill=(172, 116, 66), outline=NAVY, width=sc(3))
    g.rectangle(box(185, 458, 201, 534), fill=GOLD, outline=NAVY, width=sc(2))
    g.ellipse(box(187, 492, 199, 506), fill=TEAL_DARK)
    for gx, gy in ((164, 466), (212, 462), (192, 454)):
        g.ellipse(box(gx, gy, gx + 13, gy + 13), fill=(255, 214, 90), outline=NAVY, width=sc(2))
    # starfish on the gravel between chest and castle
    star = []
    for i in range(10):
        r = 20 if i % 2 == 0 else 9
        a = math.radians(-90 + i * 36)
        star.append((300 + r * math.cos(a), 516 + r * math.sin(a)))
    g.polygon(pts(star), fill=(250, 170, 80), outline=NAVY, width=sc(2))
    g.ellipse(box(295, 511, 305, 521), fill=CORAL)

    # gravel bed
    pebble_cols = [(244, 114, 82), (240, 178, 84), (88, 196, 196), (246, 183, 196),
                   (150, 210, 140), (255, 243, 214), (120, 160, 230)]
    for _ in range(190):
        x = rng.uniform(96, 504)
        # bowl floor curve
        floor = 372 + 240 * math.sqrt(max(0.0, 1 - ((x - 300) / 228) ** 2))
        y = rng.uniform(floor - 52, floor - 8)
        r = rng.uniform(7, 15)
        g.ellipse(box(x - r, y - r * 0.62, x + r, y + r * 0.62),
                  fill=rng.choice(pebble_cols), outline=(18, 60, 74, 120), width=sc(1))

    # the residents
    draw_fish(g, 238, 352, 62, ORANGE, (232, 96, 52))
    draw_fish(g, 402, 292, 44, (248, 128, 150), (226, 82, 116), flip=True)
    draw_fish(g, 348, 448, 34, (250, 198, 66), (240, 150, 44))
    draw_fish(g, 168, 262, 24, (96, 190, 220), (52, 140, 190))
    # bubble columns from the fishes' mouths
    for bx, by in ((306, 336), (352, 278), (386, 438), (196, 254)):
        for i in range(5):
            r = 4 + i * 1.7
            x = bx + 7 * math.sin(i * 1.7 + bx)
            y = by - i * 26
            g.ellipse(box(x - r, y - r, x + r, y + r),
                      outline=(255, 255, 255, 220), width=sc(2))
            g.ellipse(box(x - r * 0.45, y - r * 0.55, x - r * 0.1, y - r * 0.2),
                      fill=(255, 255, 255, 230))

    glass.putalpha(ImageChops.multiply(glass.getchannel("A"), bowl_mask))
    img.paste(glass, (0, 0), glass)
    d = ImageDraw.Draw(img, "RGBA")

    # glass outline, rim and highlights
    d.line(pts(outline + [outline[0]]), fill=NAVY, width=sc(6), joint="curve")
    d.ellipse(box(300 - rim_dx - 8, 140, 300 + rim_dx + 8, 178),
              fill=(214, 240, 240), outline=NAVY, width=sc(5))
    d.ellipse(box(300 - rim_dx + 12, 147, 300 + rim_dx - 12, 171), fill=(24, 116, 150))
    d.arc(box(300 - rim_dx + 26, 150, 300 + rim_dx - 60, 170), 180, 330,
          fill=(140, 220, 228), width=sc(4))
    # splash droplets and bubbles escaping the rim
    for ang in range(195, 350, 22):
        x = 300 + 74 * math.cos(math.radians(ang))
        y = 150 + 26 * math.sin(math.radians(ang))
        d.ellipse(box(x - 5, y - 5, x + 5, y + 5), fill=(140, 220, 228), outline=NAVY, width=sc(1))
    for bx, by, br in ((240, 138, 7), (360, 138, 7)):
        d.ellipse(box(bx - br, by - br, bx + br, by + br),
                  outline=(255, 255, 255, 220), width=sc(2))
        d.ellipse(box(bx - br * 0.45, by - br * 0.55, bx - br * 0.1, by - br * 0.2),
                  fill=(255, 255, 255, 230))
    # curved glass shine
    d.arc(box(104, 196, 330, 520), 118, 196, fill=(255, 255, 255, 190), width=sc(13))
    d.arc(box(128, 226, 320, 500), 128, 178, fill=(255, 255, 255, 130), width=sc(7))
    d.ellipse(box(452, 250, 478, 292), fill=(255, 255, 255, 110))

    # ---- cabinet stand ----------------------------------------------------
    d.polygon(pts([(112, 548), (488, 548), (504, 702), (96, 702)]),
              fill=TEAL, outline=NAVY, width=sc(4))
    for x in range(150, 480, 42):  # plank seams
        d.line(pts([(x, 552), (x + (x - 300) * 0.045, 698)]), fill=(10, 92, 86), width=sc(3))
    # shelf slab the bowl rests on
    d.rounded_rectangle(box(88, 530, 512, 556), radius=sc(10), fill=(146, 96, 56),
                        outline=NAVY, width=sc(4))
    d.line(pts([(96, 543), (504, 543)]), fill=(190, 138, 84), width=sc(4))

    # side display windows with tiny bowls for sale
    for wx in (140, 392):
        d.rounded_rectangle(box(wx, 584, wx + 68, 678), radius=sc(30),
                            fill=(255, 226, 156), outline=NAVY, width=sc(4))
        d.line(pts([(wx + 6, 640), (wx + 62, 640)]), fill=(146, 96, 56), width=sc(5))
        for bx, by, br, col in ((wx + 22, 622, 15, ORANGE), (wx + 47, 624, 12, (96, 190, 220)),
                                (wx + 34, 660, 14, (248, 128, 150))):
            # a tiny bowl for sale: round glass, waterline, one small fish
            d.ellipse(box(bx - br, by - br, bx + br, by + br),
                      fill=(190, 232, 238), outline=NAVY, width=sc(2))
            d.pieslice(box(bx - br, by - br, bx + br, by + br), 15, 165, fill=(64, 190, 205))
            d.ellipse(box(bx - br * 0.62, by - br * 0.34, bx + br * 0.62, by - br * 0.02),
                      fill=(150, 224, 232))
            d.ellipse(box(bx - br * 0.42, by + br * 0.08, bx + br * 0.42, by + br * 0.52), fill=col)
            d.polygon(pts([(bx - br * 0.38, by + br * 0.3), (bx - br * 0.68, by + br * 0.12),
                           (bx - br * 0.68, by + br * 0.48)]), fill=col)
            d.ellipse(box(bx + br * 0.14, by + br * 0.2, bx + br * 0.3, by + br * 0.36), fill=NAVY)
            d.ellipse(box(bx - br * 0.72, by - br * 1.02, bx + br * 0.72, by - br * 0.72),
                      fill=(214, 240, 240), outline=NAVY, width=sc(2))

    # door, with the number on a brass plate above it
    d.pieslice(box(246, 578, 354, 686), 180, 360, fill=(172, 66, 52), outline=NAVY, width=sc(4))
    d.rectangle(box(246, 632, 354, 702), fill=(172, 66, 52))
    d.line(pts([(246, 632), (246, 702)]), fill=NAVY, width=sc(4))
    d.line(pts([(354, 632), (354, 702)]), fill=NAVY, width=sc(4))
    d.line(pts([(300, 588), (300, 702)]), fill=(140, 50, 40), width=sc(3))
    # round door window with a fish looking out
    d.ellipse(box(272, 606, 328, 662), fill=(190, 232, 238), outline=GOLD, width=sc(6))
    d.ellipse(box(282, 626, 318, 648), fill=ORANGE)
    d.polygon(pts([(284, 637), (272, 628), (272, 646)]), fill=(232, 96, 52))
    d.ellipse(box(306, 630, 312, 636), fill=NAVY)
    d.ellipse(box(338, 664, 350, 676), fill=GOLD, outline=NAVY, width=sc(2))
    # brass number plate
    d.rounded_rectangle(box(238, 556, 362, 596), radius=sc(12), fill=GOLD,
                        outline=NAVY, width=sc(4))
    for sx in (250, 350):
        d.ellipse(box(sx - 4, 572, sx + 4, 580), fill=NAVY)
    num_font = fit_font(d, "331", 96, 34)
    d.text((sc(300), sc(577)), "331", font=num_font, fill=TEAL_DARK, anchor="mm")
    # step
    d.rounded_rectangle(box(232, 696, 368, 716), radius=sc(6), fill=(222, 190, 158),
                        outline=NAVY, width=sc(3))

    # ---- sign board --------------------------------------------------------
    for px in (218, 382):  # short mounts from the sign down to the rim
        d.rectangle(box(px - 7, 104, px + 7, 152), fill=(146, 96, 56), outline=NAVY, width=sc(3))
    d.rounded_rectangle(box(56, 30, 544, 122), radius=sc(26), fill=TEAL_DARK,
                        outline=GOLD, width=sc(6))
    d.rounded_rectangle(box(68, 42, 532, 110), radius=sc(18), outline=(255, 243, 214, 160),
                        width=sc(2))
    name_font = fit_font(d, "BOWL & BUBBLE", 452, 58)
    d.text((sc(302), sc(79)), "BOWL & BUBBLE", font=name_font, fill=(9, 40, 50), anchor="mm")
    d.text((sc(300), sc(76)), "BOWL & BUBBLE", font=name_font, fill=CREAM, anchor="mm")
    # gold studs in the sign corners, clear of the lettering
    for sx, sy in ((82, 52), (518, 52), (82, 100), (518, 100)):
        d.ellipse(box(sx - 5, sy - 5, sx + 5, sy + 5), fill=GOLD, outline=NAVY, width=sc(1))

    # bunting from the sign corners to the bowl
    bunt_cols = [CORAL, GOLD, (88, 196, 196), (246, 183, 196), (150, 210, 140)]
    for (x0, y0), (x1, y1), sag in (((62, 116), (96, 300), 34), ((538, 116), (504, 300), 34)):
        prev = None
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            if prev:
                d.line(pts([prev, (x, y)]), fill=NAVY, width=sc(2))
            prev = (x, y)
        for i in range(6):
            t = (i + 0.5) / 6
            x = x0 + (x1 - x0) * t
            y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
            d.polygon(pts([(x - 13, y), (x + 13, y), (x, y + 26)]),
                      fill=bunt_cols[i % len(bunt_cols)], outline=NAVY, width=sc(2))

    # ---- pavement props ----------------------------------------------------
    # bucket + net, left
    d.polygon(pts([(58, 648), (112, 648), (104, 706), (66, 706)]),
              fill=(88, 160, 196), outline=NAVY, width=sc(3))
    d.ellipse(box(58, 638, 112, 658), fill=(150, 214, 232), outline=NAVY, width=sc(3))
    d.arc(box(62, 612, 108, 656), 180, 360, fill=NAVY, width=sc(3))
    # a goldfish tail splashing out of the bucket
    d.polygon(pts([(85, 648), (63, 616), (85, 630), (107, 616)]),
              fill=ORANGE, outline=NAVY, width=sc(2))
    d.line(pts([(85, 648), (85, 630)]), fill=(232, 96, 52), width=sc(3))
    for dx, dy in ((58, 628), (114, 632), (70, 606), (104, 600)):
        d.ellipse(box(dx - 4, dy - 4, dx + 4, dy + 4), fill=(140, 220, 228), outline=NAVY, width=sc(1))
    # crate of spare bowls, right
    d.rectangle(box(478, 656, 552, 708), fill=(172, 116, 66), outline=NAVY, width=sc(3))
    for y in (672, 690):
        d.line(pts([(478, y), (552, y)]), fill=(146, 96, 56), width=sc(3))
    for bx, by, br in ((500, 640, 20), (534, 646, 16)):
        d.ellipse(box(bx - br, by - br, bx + br, by + br), fill=(190, 232, 238, 220),
                  outline=NAVY, width=sc(3))
        d.pieslice(box(bx - br, by - br, bx + br, by + br), 15, 165, fill=(64, 190, 205))
        d.ellipse(box(bx - br * 0.42, by + br * 0.08, bx + br * 0.42, by + br * 0.52), fill=ORANGE)
        d.ellipse(box(bx + br * 0.14, by + br * 0.2, bx + br * 0.3, by + br * 0.36), fill=NAVY)
        d.ellipse(box(bx - br * 0.72, by - br * 1.02, bx + br * 0.72, by - br * 0.72),
                  fill=(214, 240, 240), outline=NAVY, width=sc(2))
    # potted plant, far left
    d.polygon(pts([(16, 668), (52, 668), (46, 708), (22, 708)]), fill=CORAL,
              outline=NAVY, width=sc(3))
    for ang in (-50, -25, 0, 25, 50):
        ex = 34 + 30 * math.sin(math.radians(ang))
        ey = 668 - 40 * math.cos(math.radians(ang))
        d.line(pts([(34, 668), (ex, ey)]), fill=(34, 150, 92), width=sc(6))
        d.ellipse(box(ex - 9, ey - 9, ex + 9, ey + 9), fill=(52, 178, 110), outline=NAVY, width=sc(2))

    draw_cat(d, 466, 764)

    out = img.resize((W, H), Image.LANCZOS)
    output_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    out.save(output_dir / "entry.png")


if __name__ == "__main__":
    main()
