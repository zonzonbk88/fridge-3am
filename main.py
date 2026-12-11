#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A cheese wedge treats the fridge bulb as its own private beach sun:
striped towel, beach umbrella, sunglasses, a drink with a tiny umbrella,
mayonnaise for sunscreen -- while the ice cube next to it melts in panic.

Draws one 1024x1024 PNG. In the grading sandbox it writes
/output/entry.png; locally (no writable /output) it writes entry.png
next to this file. An explicit output path may be given as argv[1].
Deterministic: no randomness anywhere.
"""

import math
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter


def clip_to(layer, mask):
    """Keep layer only where mask is set, preserving its own alpha."""
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), mask))
    return layer

SS = 2            # supersample factor, downscaled at the end
W = 1024          # final size


def s(v):
    return v * SS


def pts(seq):
    return [(x * SS, y * SS) for x, y in seq]


# ---------------------------------------------------------------- palette
INK = (38, 26, 18)          # warm near-black outline
WALL_TOP = (16, 42, 78)
WALL_BOT = (7, 18, 38)
WALL_SIDE = (10, 28, 54)
SHELF_BG = (24, 52, 88)
JAR = (30, 62, 102)
JAR_RIM = (86, 140, 190)
SHELF_TOP = (168, 205, 232)
SHELF_FRONT = (96, 140, 182)
CRISPER = (20, 48, 84)
BULB = (255, 226, 140)
BULB_CORE = (255, 248, 214)
WARM = (255, 196, 92)
CHEESE = (255, 196, 64)
CHEESE_DARK = (240, 156, 40)
CHEESE_HOLE = (232, 146, 32)
RIND = (214, 110, 30)
CORAL = (244, 96, 76)
CREAM = (255, 240, 214)
TEAL = (64, 178, 178)
ICE = (196, 236, 250)
ICE_EDGE = (120, 196, 232)
OLIVE = (120, 168, 64)


def vertical_gradient(top, bottom):
    small = Image.new("RGB", (1, 256))
    for i in range(256):
        t = i / 255.0
        small.putpixel((0, i), tuple(int(top[c] + (bottom[c] - top[c]) * t)
                                      for c in range(3)))
    return small.resize((W * SS, W * SS))


def glow_layer(center, radius, color, max_alpha):
    """Soft radial glow on its own layer."""
    layer = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 48
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(max_alpha * (1 - i / steps) ** 1.6)
        d.ellipse([s(center[0] - r), s(center[1] - r),
                   s(center[0] + r), s(center[1] + r)],
                  fill=color + (a,))
    return layer


def limb(d, points, width=13, color=INK):
    d.line(pts(points), fill=color, width=s(width), joint="curve")
    for x, y in points:
        d.ellipse([s(x - width / 2), s(y - width / 2),
                   s(x + width / 2), s(y + width / 2)], fill=color)


def sunglasses(d, cx, cy, w=150, tilt=0):
    """Black shades centred at (cx, cy), total width w."""
    layer = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    lens_w, lens_h = w * 0.42, w * 0.30
    gap = w * 0.10
    for sign in (-1, 1):
        x0 = cx + sign * gap / 2 + (0 if sign > 0 else -lens_w)
        ld.rounded_rectangle([s(x0), s(cy - lens_h / 2),
                              s(x0 + lens_w), s(cy + lens_h / 2)],
                             radius=s(lens_h * 0.42), fill=(24, 22, 30, 255))
        # glass shine
        ld.line(pts([(x0 + lens_w * 0.18, cy + lens_h * 0.30),
                     (x0 + lens_w * 0.48, cy - lens_h * 0.30)]),
                fill=(255, 255, 255, 110), width=s(9))
        ld.line(pts([(x0 + lens_w * 0.55, cy + lens_h * 0.30),
                     (x0 + lens_w * 0.78, cy - lens_h * 0.30)]),
                fill=(255, 255, 255, 70), width=s(6))
    ld.line(pts([(cx - gap / 2, cy - lens_h * 0.18),
                 (cx + gap / 2, cy - lens_h * 0.18)]),
            fill=(24, 22, 30, 255), width=s(10))
    if tilt:
        layer = layer.rotate(tilt, resample=Image.BICUBIC,
                             center=(s(cx), s(cy)))
    return layer


def wedge_points(tip, top, bottom, bulge=46):
    """Cheese wedge outline: pointy tip, curved rind edge top->bottom."""
    out = [tip, top]
    for i in range(1, 12):
        t = i / 12.0
        x = top[0] + (bottom[0] - top[0]) * t + bulge * math.sin(math.pi * t)
        y = top[1] + (bottom[1] - top[1]) * t
        out.append((x, y))
    out.append(bottom)
    return out


def draw():
    img = vertical_gradient(WALL_TOP, WALL_BOT).convert("RGBA")
    d = ImageDraw.Draw(img)

    # ---- fridge interior shell -------------------------------------------
    d.polygon(pts([(0, 0), (96, 70), (96, 1024), (0, 1024)]), fill=WALL_SIDE)
    d.polygon(pts([(1024, 0), (928, 70), (928, 1024), (1024, 1024)]),
              fill=WALL_SIDE)
    d.polygon(pts([(0, 0), (1024, 0), (928, 70), (96, 70)]), fill=(13, 34, 64))

    # ---- background shelf with jar silhouettes ---------------------------
    d.rectangle([s(96), s(300), s(928), s(316)], fill=SHELF_BG)
    jars = [  # x, w, h, lid?
        (128, 74, 118), (216, 56, 92), (752, 62, 104), (828, 78, 128),
    ]
    for x, w, h in jars:
        d.rounded_rectangle([s(x), s(300 - h), s(x + w), s(300)],
                            radius=s(14), fill=JAR)
        d.rectangle([s(x + 6), s(300 - h - 16), s(x + w - 6), s(300 - h + 4)],
                    fill=(22, 48, 80))
        d.line(pts([(x + 12, 300 - h + 22), (x + 12, 288)]),
               fill=JAR_RIM, width=s(5))
    # milk carton silhouette, far right of the top shelf
    d.polygon(pts([(668, 300), (668, 214), (700, 188), (732, 214), (732, 300)]),
              fill=JAR)
    d.line(pts([(682, 232), (682, 288)]), fill=JAR_RIM, width=s(5))

    # ---- clock showing 3:00 ----------------------------------------------
    cx, cy, r = 862, 128, 52
    d.ellipse([s(cx - r), s(cy - r), s(cx + r), s(cy + r)],
              fill=CREAM, outline=INK, width=s(7))
    for ang in range(0, 360, 90):
        x1 = cx + (r - 14) * math.sin(math.radians(ang))
        y1 = cy - (r - 14) * math.cos(math.radians(ang))
        x2 = cx + (r - 6) * math.sin(math.radians(ang))
        y2 = cy - (r - 6) * math.cos(math.radians(ang))
        d.line(pts([(x1, y1), (x2, y2)]), fill=INK, width=s(6))
    d.line(pts([(cx, cy), (cx, cy - r + 16)]), fill=INK, width=s(8))       # minute -> 12
    d.line(pts([(cx, cy), (cx + r - 22, cy)]), fill=CORAL, width=s(10))    # hour -> 3
    d.ellipse([s(cx - 7), s(cy - 7), s(cx + 7), s(cy + 7)], fill=INK)

    # ---- the bulb = the sun ----------------------------------------------
    bx, by = 548, 168
    img.alpha_composite(glow_layer((bx, by), 430, WARM, 120))
    d = ImageDraw.Draw(img)
    # light cone down to the shelf
    cone = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cone)
    cd.polygon(pts([(bx - 52, by + 40), (bx + 52, by + 40),
                    (880, 790), (190, 790)]), fill=WARM + (66,))
    img.alpha_composite(cone.filter(ImageFilter.GaussianBlur(s(26))))
    d = ImageDraw.Draw(img)
    # rays
    for ang in range(-160, 161, 32):
        if -20 < ang < 200 and 60 < ang < 120:
            continue
        a = math.radians(ang)
        x1, y1 = bx + 96 * math.cos(a), by + 96 * math.sin(a)
        x2, y2 = bx + 132 * math.cos(a), by + 132 * math.sin(a)
        if y2 > by + 92:
            continue
        d.line(pts([(x1, y1), (x2, y2)]), fill=WARM, width=s(11))
    # socket + bulb
    d.polygon(pts([(bx - 34, 62), (bx + 34, 62), (bx + 26, 112), (bx - 26, 112)]),
              fill=(128, 144, 168), outline=INK, width=s(6))
    d.ellipse([s(bx - 74), s(by - 74), s(bx + 74), s(by + 74)],
              fill=BULB, outline=INK, width=s(7))
    d.ellipse([s(bx - 46), s(by - 46), s(bx + 46), s(by + 46)], fill=BULB_CORE)
    # small highlight crescent (a drawn filament reads as a letter at
    # thumbnail size, so the glowing orb + socket + rays carry "bulb")

    # ---- main shelf + crisper --------------------------------------------
    d.rectangle([s(96), s(764), s(928), s(792)], fill=SHELF_TOP)
    d.rectangle([s(96), s(792), s(928), s(828)], fill=SHELF_FRONT)
    d.rectangle([s(96), s(828), s(928), s(1024)], fill=CRISPER)
    d.rounded_rectangle([s(150), s(862), s(874), s(986)], radius=s(22),
                        outline=(52, 96, 140), width=s(8))
    d.line(pts([(420, 892), (604, 892)]), fill=(86, 140, 190), width=s(12))
    # faint vegetable silhouettes behind the crisper front
    veg_layer = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    vd = ImageDraw.Draw(veg_layer)
    veg = (52, 110, 104, 105)
    for vx, vy, vr in [(252, 952, 40), (314, 962, 32), (702, 956, 38),
                       (760, 964, 29)]:
        vd.ellipse([s(vx - vr), s(vy - vr), s(vx + vr), s(vy + vr)], fill=veg)
    vd.ellipse([s(452), s(922), s(520), s(982)], fill=veg)
    vd.ellipse([s(528), s(930), s(588), s(982)], fill=veg)
    img.alpha_composite(veg_layer)
    d = ImageDraw.Draw(img)
    # warm pool of light on the shelf
    pool = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pool)
    pd.ellipse([s(150), s(690), s(900), s(812)], fill=WARM + (86,))
    img.alpha_composite(pool.filter(ImageFilter.GaussianBlur(s(30))))
    d = ImageDraw.Draw(img)

    # ---- beach umbrella (left) -------------------------------------------
    ux, uy = 306, 462          # canopy centre
    d.line(pts([(ux, uy - 6), (358, 772)]), fill=(120, 78, 44), width=s(13))
    canopy = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    ud = ImageDraw.Draw(canopy)
    R = 188
    for i in range(6):
        a0 = 180 + i * 30
        col = CORAL if i % 2 == 0 else CREAM
        ud.pieslice([s(ux - R), s(uy - R * 0.72), s(ux + R), s(uy + R * 0.72)],
                    start=a0, end=a0 + 30, fill=col + (255,))
    mask = Image.new("L", (W * SS, W * SS), 0)
    md = ImageDraw.Draw(mask)
    md.pieslice([s(ux - R), s(uy - R * 0.72), s(ux + R), s(uy + R * 0.72)],
                start=180, end=360, fill=255)
    clip_to(canopy, mask)
    img.alpha_composite(canopy)
    d = ImageDraw.Draw(img)
    d.arc([s(ux - R), s(uy - R * 0.72), s(ux + R), s(uy + R * 0.72)],
          start=180, end=360, fill=INK, width=s(7))
    d.line(pts([(ux - R, uy), (ux + R, uy)]), fill=INK, width=s(6))
    d.ellipse([s(ux - 11), s(uy - R * 0.72 - 26), s(ux + 11), s(uy - R * 0.72 + 2)],
              fill=CORAL, outline=INK, width=s(5))

    # ---- striped towel -----------------------------------------------------
    towel = [(196, 724), (806, 700), (872, 788), (150, 800)]
    tmask = Image.new("L", (W * SS, W * SS), 0)
    ImageDraw.Draw(tmask).polygon(pts(towel), fill=255)
    tlayer = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    td = ImageDraw.Draw(tlayer)
    td.polygon(pts(towel), fill=CREAM + (255,))
    for i in range(9):
        x = 150 + i * 84
        col = CORAL if i % 2 == 0 else TEAL
        td.polygon(pts([(x, 690), (x + 42, 690), (x + 16, 812), (x - 26, 812)]),
                   fill=col + (255,))
    clip_to(tlayer, tmask)
    # soft shadow under towel
    sh = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([s(140), s(748), s(900), s(826)],
                               fill=(4, 10, 24, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(s(16))))
    img.alpha_composite(tlayer)
    d = ImageDraw.Draw(img)
    d.polygon(pts(towel), outline=INK, width=s(6))

    # ---- cheese wedge sunbathing ------------------------------------------
    tip, top, bottom = (318, 706), (612, 498), (636, 720)
    # rind (shifted copy peeking out on the curved side)
    rind = [(x + 26, y + 8) for x, y in wedge_points(tip, top, bottom)]
    d.polygon(pts(rind), fill=RIND, outline=INK, width=s(7))
    body = wedge_points(tip, top, bottom)
    d.polygon(pts(body), fill=CHEESE, outline=INK, width=s(7))
    # holes, clipped to the body
    cmask = Image.new("L", (W * SS, W * SS), 0)
    ImageDraw.Draw(cmask).polygon(pts(body), fill=255)
    holes = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    hd = ImageDraw.Draw(holes)
    for hx, hy, hr in [(438, 642, 36), (540, 690, 23), (398, 688, 16),
                       (428, 598, 15)]:
        hd.ellipse([s(hx - hr), s(hy - hr), s(hx + hr), s(hy + hr)],
                   fill=CHEESE_HOLE + (255,))
        hd.arc([s(hx - hr), s(hy - hr), s(hx + hr), s(hy + hr)],
               start=20, end=200, fill=CHEESE_DARK + (255,), width=s(6))
    clip_to(holes, cmask)
    img.alpha_composite(holes)
    d = ImageDraw.Draw(img)
    # legs crossed in the air at the tip end, feet up, clear of the ice cube
    limb(d, [(348, 690), (312, 664), (282, 664), (254, 686)])
    limb(d, [(360, 712), (320, 704), (288, 676), (264, 636)])
    for fx, fy in [(246, 690), (258, 628)]:
        d.ellipse([s(fx - 27), s(fy - 15), s(fx + 27), s(fy + 15)],
                  fill=CHEESE_DARK, outline=INK, width=s(6))
    # arm holding a drink (the other arm stays tucked behind the wedge:
    # a second drawn arm read as a strap / magnifying glass in testing)
    limb(d, [(646, 664), (690, 668), (722, 644)])
    # face: shades + contented smile + cheek
    img.alpha_composite(sunglasses(d, 540, 592, w=168, tilt=-6))
    d = ImageDraw.Draw(img)
    d.arc([s(516), s(612), s(584), s(664)], start=15, end=150,
          fill=INK, width=s(9))
    cheek = Image.new("RGBA", (W * SS, W * SS), (0, 0, 0, 0))
    ImageDraw.Draw(cheek).ellipse([s(596), s(622), s(646), s(656)],
                                  fill=(244, 120, 90, 130))
    img.alpha_composite(cheek.filter(ImageFilter.GaussianBlur(s(8))))
    d = ImageDraw.Draw(img)

    # drink cup with straw + tiny umbrella, in hand
    cup = [(700, 588), (764, 588), (754, 668), (710, 668)]
    d.polygon(pts(cup), fill=(255, 150, 60), outline=INK, width=s(6))
    d.rectangle([s(694), s(578), s(770), s(596)], fill=CREAM,
                outline=INK, width=s(6))
    d.line(pts([(742, 580), (762, 516), (792, 508)]), fill=CORAL, width=s(11),
           joint="curve")
    d.line(pts([(716, 584), (688, 522)]), fill=INK, width=s(6))
    for i, col in enumerate([TEAL, CREAM, TEAL]):
        a0 = 180 + i * 60
        d.pieslice([s(688 - 52), s(522 - 38), s(688 + 52), s(522 + 38)],
                   start=a0, end=a0 + 60, fill=col, outline=INK, width=s(4))

    # sunscreen bottle standing on the towel (a lying tube read as a
    # cigarette); sun-dot label, no words needed
    d.rounded_rectangle([s(692), s(700), s(740), s(776)], radius=s(12),
                        fill=CREAM, outline=INK, width=s(6))
    d.rectangle([s(702), s(678), s(730), s(702)], fill=CORAL,
                outline=INK, width=s(6))
    d.ellipse([s(704), s(720), s(728), s(744)], fill=(255, 196, 64),
              outline=INK, width=s(4))

    # ---- ice cube melting in panic (left foreground) ----------------------
    d.ellipse([s(100), s(756), s(272), s(802)], fill=(140, 210, 240),
               outline=ICE_EDGE, width=s(5))                    # puddle
    d.rounded_rectangle([s(118), s(652), s(222), s(766)], radius=s(30),
                        fill=ICE, outline=ICE_EDGE, width=s(7))
    d.rounded_rectangle([s(136), s(668), s(174), s(706)], radius=s(14),
                        fill=(255, 255, 255))
    # drips
    for dx, dy in [(128, 740), (210, 726), (174, 756)]:
        d.polygon(pts([(dx - 10, dy), (dx + 10, dy), (dx, dy + 30)]),
                  fill=ICE, outline=ICE_EDGE, width=s(4))
    # worried face looking up at the bulb
    for ex in (150, 190):
        d.ellipse([s(ex - 13), s(696), s(ex + 13), s(728)], fill=(255, 255, 255),
                   outline=INK, width=s(5))
        d.ellipse([s(ex + 2), s(698), s(ex + 12), s(710)], fill=INK)
    d.arc([s(154), s(732), s(190), s(758)], start=200, end=340,
          fill=INK, width=s(7))                                  # wavy frown
    limb(d, [(124, 706), (94, 668)], width=10)                   # arms up
    limb(d, [(218, 706), (248, 664)], width=10)

    # ---- olive buddy with shades (right, small) ---------------------------
    d.ellipse([s(786), s(664), s(874), s(756)], fill=OLIVE,
               outline=INK, width=s(6))
    d.ellipse([s(816), s(676), s(844), s(704)], fill=CORAL,
               outline=INK, width=s(4))
    # blissful closed eyes + smile (tiny shades read as scribble at this size)
    d.arc([s(800), s(706), s(826), s(728)], start=200, end=340,
          fill=INK, width=s(6))
    d.arc([s(836), s(706), s(862), s(728)], start=200, end=340,
          fill=INK, width=s(6))
    d.arc([s(818), s(722), s(848), s(746)], start=15, end=165,
          fill=INK, width=s(6))

    # inner frame line
    d.rounded_rectangle([s(96), s(70), s(928), s(1024)], radius=s(26),
                       outline=(70, 118, 168), width=s(6))

    return img.convert("RGB").resize((W, W), Image.LANCZOS)


def main():
    if len(sys.argv) > 1:
        out = sys.argv[1]
    elif os.path.isdir("/output") and os.access("/output", os.W_OK):
        out = "/output/entry.png"
    else:
        out = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                           "entry.png")
    img = draw()
    img.save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
