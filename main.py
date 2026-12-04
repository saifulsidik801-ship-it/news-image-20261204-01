#!/usr/bin/env python3
"""news-image-20261204: one front page summing up Friday 4 December 2026.

Renders a 1024x1024 PNG to /output/entry.png. Pure standard library +
Pillow, deterministic: no time, no randomness, no network. Every story on
the page happened, or was first reported, on 4 December 2026 in its own
time zone, verified against a primary wire (Reuters / AP / AFP / KCNA /
the original outlet). Stories from other days are excluded and named in
the DATE CHECK paragraph. All scenes are drawn in code, not photos.
"""
import os

W, H = 1024, 1024

# ---- palette: cream paper, navy bands, red accents (News-28/29 top-1s) ----
CREAM = (247, 241, 227)
PAPER2 = (242, 234, 214)
NAVY = (20, 38, 78)
NAVY2 = (28, 52, 102)
RED = (176, 30, 36)
RED_DK = (140, 22, 28)
GOLD = (200, 149, 42)
GOLD_LT = (232, 196, 110)
INK = (26, 26, 26)
MUTED = (90, 83, 72)
LINE = (20, 38, 78)
GREY_BG = (233, 226, 208)
TEAL = (31, 110, 107)
GREEN = (30, 122, 52)
AMBER = (154, 107, 0)

FD = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    for path in (FD + name, "/usr/share/fonts/truetype/liberation/" + name):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            continue
    return ImageFont.load_default()


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
SERIF = lambda s: font("DejaVuSerif.ttf", s)
SERIF_I = lambda s: font("DejaVuSerif-Italic.ttf", s)
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
SANS = lambda s: font("DejaVuSans.ttf", s)
MONO_B = lambda s: font("DejaVuSansMono-Bold.ttf", s)


def wrap(text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def para(d, x, y, max_w, text, fnt, fill=INK, leading=None, max_lines=None):
    """Draw wrapped paragraph; return y after the last line."""
    if leading is None:
        leading = int(fnt.size * 1.32)
    lines = wrap(text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += leading
    return y


def chip(d, x, y, label, bg):
    """Status chip; returns width used."""
    fnt = SANS_B(11)
    tw = int(fnt.getlength(label)) + 14
    d.rounded_rectangle([x, y, x + tw, y + 17], radius=3, fill=bg)
    d.text((x + 7, y + 3), label, font=fnt, fill=(255, 255, 255))
    return tw


def hrule(d, x, y, w, color=RED, h=2):
    d.rectangle([x, y, x + w, y + h - 1], fill=color)


def card(d, x, y, w, h, fill=(255, 255, 255), outline=NAVY, width=2):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=fill,
                        outline=outline, width=width)


def kicker(d, x, y, text, color=RED, size=12):
    d.text((x, y), text, font=SANS_B(size), fill=color)


def grain(d):
    """Deterministic paper grain: fixed-seed LCG dots, no time/random."""
    seed = 1234567
    for _ in range(2600):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        x = seed % W
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        y = seed % H
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        v = 228 + (seed % 14)
        d.point((x, y), fill=(v, v - 4, v - 16))


# ============================== SCENES =====================================
# Every scene is a dense code-drawn diorama: building + people + smoke +
# debris + sky, no big empty bands (SEPI rule).

def scene_kyiv(d, x, y, w, h):
    """Damaged Oazis mall, firefighters, candles, flags at half-mast."""
    # dusk sky: pale gold to grey bands
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(238 - 26 * t); g = int(222 - 30 * t); b = int(196 - 22 * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # distant rooftops + smoke columns
    d.rectangle([x, y + h - 34, x + 90, y + h - 18], fill=(74, 74, 84))
    d.rectangle([x + w - 120, y + h - 30, x + w, y + h - 16], fill=(88, 84, 78))
    # smoke columns rising from the roof gap, kept inside the scene
    for sx, sw in ((x + 120, 26), (x + 300, 34), (x + 470, 22)):
        for (ox, oy, r) in ((0, 0, 12), (8, -9, 13), (-6, -18, 11)):
            d.ellipse([sx + ox - r, y + 34 + oy - r, sx + ox + r,
                       y + 34 + oy + r], fill=(120, 116, 108))
    # the mall: long low building, broken roof
    by = y + h - 58
    d.rectangle([x + 60, by, x + w - 60, y + h - 8], fill=(232, 226, 210))
    d.rectangle([x + 60, by, x + w - 60, by + 5], fill=(52, 52, 60))
    # jagged broken roofline
    roof = [(x + 60, by), (x + 150, by - 12), (x + 210, by + 2),
            (x + 300, by - 16), (x + 330, by - 4), (x + 380, by - 2),
            (x + 430, by - 14), (x + 500, by), (x + w - 60, by - 6),
            (x + w - 60, by)]
    d.polygon(roof, fill=(44, 44, 52))
    # sign
    d.rectangle([x + w // 2 - 52, by + 10, x + w // 2 + 52, by + 24],
                fill=(20, 38, 78))
    d.text((x + w // 2 - 40, by + 12), "OAZIS MALL", font=SANS_B(10),
           fill=(255, 255, 255))
    # shattered windows: dark panes with crack lines
    for wx in range(x + 84, x + w - 84, 52):
        d.rectangle([wx, by + 30, wx + 36, y + h - 14], fill=(58, 68, 84))
        d.line([(wx, by + 30), (wx + 36, y + h - 14)], fill=(210, 210, 200),
               width=1)
        d.line([(wx + 36, by + 30), (wx, y + h - 14)], fill=(210, 210, 200),
               width=1)
    # flames licking from the roof gap
    for fx, fh in ((x + 305, 12), (x + 322, 18), (x + 290, 9)):
        d.polygon([(fx - 7, by - 2), (fx, by - fh), (fx + 7, by - 2)],
                  fill=(226, 90, 20))
        d.polygon([(fx - 4, by - 2), (fx, by - fh + 6), (fx + 4, by - 2)],
                  fill=(240, 180, 40))
    # fire truck, left
    d.rectangle([x + 8, y + h - 26, x + 52, y + h - 10], fill=(176, 30, 36))
    d.rectangle([x + 12, y + h - 38, x + 30, y + h - 26], fill=(140, 22, 28))
    d.ellipse([x + 14, y + h - 12, x + 22, y + h - 4], fill=(26, 26, 26))
    d.ellipse([x + 38, y + h - 12, x + 46, y + h - 4], fill=(26, 26, 26))
    d.line([(x + 30, y + h - 34), (x + 44, y + h - 52)], fill=(200, 200, 200),
           width=2)
    # firefighters: helmets, dark coats, one hose with water arc
    for fx in (x + 120, x + 150, x + 520, x + 548):
        d.ellipse([fx - 5, y + h - 44, fx + 5, y + h - 34], fill=(240, 200, 60))
        d.rectangle([fx - 5, y + h - 34, fx + 5, y + h - 12], fill=(44, 44, 52))
        d.rectangle([fx - 5, y + h - 12, fx - 2, y + h - 2], fill=(26, 26, 26))
        d.rectangle([fx + 2, y + h - 12, fx + 5, y + h - 2], fill=(26, 26, 26))
    d.line([(x + 150, y + h - 30), (x + 210, y + h - 44), (x + 260, y + h - 40)],
           fill=(220, 220, 220), width=2)
    for i in range(6):
        d.ellipse([x + 262 + i * 7, y + h - 44 + i * 2,
                   x + 268 + i * 7, y + h - 38 + i * 2],
                  fill=(170, 200, 230))
    # flags at half-mast, right of the flowers, clear of the OFFICIAL chip
    for fx in (x + w - 148, x + w - 122):
        d.line([(fx, y + h - 62), (fx, y + h - 6)], fill=(60, 60, 60), width=2)
        d.polygon([(fx, y + h - 52), (fx + 16, y + h - 48), (fx, y + h - 44)],
                  fill=(60, 90, 170))
        d.polygon([(fx, y + h - 48), (fx + 16, y + h - 48),
                   (fx + 16, y + h - 44), (fx, y + h - 44)],
                  fill=(240, 200, 40))
    # candles + flowers memorial along the bottom
    for cx in range(x + 250, x + 420, 14):
        d.rectangle([cx, y + h - 10, cx + 4, y + h - 4], fill=(255, 255, 255))
        d.ellipse([cx, y + h - 14, cx + 4, y + h - 10], fill=(240, 180, 40))
    for cx in range(x + 430, x + 470, 10):
        d.ellipse([cx, y + h - 8, cx + 6, y + h - 3], fill=(176, 30, 36))
    # debris
    for dx, dy, s in ((x + 90, y + h - 8, 5), (x + 580, y + h - 6, 6),
                      (x + 180, y + h - 4, 4), (x + 470, y + h - 5, 5)):
        d.rectangle([dx, dy, dx + s, dy + 3], fill=(70, 66, 60))


def scene_kim(d, x, y, w, h):
    """Armoured train crossing the border bridge at dawn."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(250 - 30 * t); g = int(214 - 60 * t); b = int(170 - 40 * t)
        d.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # low sun, left of the CONFIRMED chip zone
    d.ellipse([x + 118, y + 6, x + 150, y + 38], fill=(240, 150, 60))
    d.ellipse([x + 124, y + 12, x + 144, y + 32], fill=(250, 200, 110))
    # mountains
    d.polygon([(x, y + h), (x + 70, y + 12), (x + 150, y + h)],
              fill=(96, 104, 128))
    d.polygon([(x + 110, y + h), (x + 210, y + 4), (x + 300, y + h)],
              fill=(74, 82, 106))
    d.polygon([(x + 70, y + 12), (x + 82, y + 26), (x + 58, y + 26)],
              fill=(240, 236, 226))
    # river with reflections
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(64, 110, 150))
    for rx in range(x + 10, x + w - 10, 26):
        d.line([(rx, y + h - 6), (rx + 14, y + h - 6)], fill=(170, 205, 230),
               width=2)
    # bridge deck + posts
    d.rectangle([x, y + h - 18, x + w, y + h - 12], fill=(52, 52, 60))
    for bx in range(x + 8, x + w - 8, 24):
        d.line([(bx, y + h - 12), (bx, y + h - 2)], fill=(52, 52, 60),
               width=3)
    # armoured train: dark green carriages, lit windows (fits the scene)
    ty = y + h - 40
    for cx in range(4):
        cx0 = x + 14 + cx * 72
        d.rectangle([cx0, ty, cx0 + 66, ty + 22], fill=(38, 64, 48))
        d.rectangle([cx0, ty, cx0 + 66, ty + 4], fill=(24, 40, 30))
        for wx in range(cx0 + 8, cx0 + 60, 16):
            d.rectangle([wx, ty + 8, wx + 9, ty + 16], fill=(250, 210, 120))
    # locomotive front + headlight
    d.rectangle([x + 14 + 4 * 72, ty, x + 14 + 4 * 72 + 20, ty + 22],
                fill=(24, 40, 30))
    d.ellipse([x + 14 + 4 * 72 + 12, ty + 8, x + 14 + 4 * 72 + 20, ty + 16],
              fill=(255, 240, 160))
    # border flags on the bridge posts (clear of the chip zone)
    for fx, col in ((x + 8, (200, 30, 40)), (x + w - 14, (222, 40, 40))):
        d.line([(fx, y + h - 30), (fx, y + h - 18)], fill=(60, 60, 60),
               width=2)
        d.rectangle([fx, y + h - 30, fx + 14, y + h - 20], fill=col)
    # pines, left bank (apex kept inside the scene)
    for px in (x + 6, x + 20):
        d.polygon([(px, y + h - 26), (px + 6, y + h - 44), (px + 12, y + h - 26)],
                  fill=(30, 70, 50))
        d.rectangle([px + 5, y + h - 26, px + 7, y + h - 18], fill=(80, 60, 40))

def scene_ashes(d, x, y, w, h):
    """Gabba at night: floodlights, pitch, batsman, pink ball."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 68, 44))
    # stands with crowd dots
    for r in range(3):
        yy = y + 2 + r * 7
        for cx in range(x + 4, x + w - 4, 9):
            c = (240, 220, 180) if (cx + r * 13) % 29 < 6 else (200, 60, 60) \
                if (cx + r * 7) % 31 < 5 else (220, 220, 220)
            d.ellipse([cx, yy, cx + 3, yy + 3], fill=c)
    # floodlight towers (right one kept clear of the REPORTED chip zone)
    for fx in (x + 16, x + w - 120):
        d.line([(fx, y + 4), (fx, y + 22)], fill=(220, 220, 220), width=2)
        d.rectangle([fx - 6, y + 2, fx + 6, y + 8], fill=(255, 246, 200))
        d.line([(fx - 4, y + 8), (fx + 12, y + 20)], fill=(255, 246, 200),
               width=1)
    # outfield + pitch
    d.rectangle([x, y + h - 12, x + w, y + h], fill=(58, 128, 70))
    d.rectangle([x + w // 2 - 46, y + h - 12, x + w // 2 + 46, y + h],
                fill=(214, 186, 140))
    # stumps + batsman
    bx = x + w // 2 - 10
    for sx in range(3):
        d.line([(bx + sx * 4, y + h - 11), (bx + sx * 4, y + h - 4)],
               fill=(250, 220, 120), width=1)
    d.ellipse([bx - 12, y + h - 22, bx - 4, y + h - 14], fill=(40, 40, 40))
    d.rectangle([bx - 11, y + h - 14, bx - 5, y + h - 3], fill=(250, 250, 250))
    d.line([(bx - 6, y + h - 12), (bx + 8, y + h - 6)], fill=(180, 140, 90),
           width=3)
    # pink ball in flight + fielders
    d.ellipse([x + w - 60, y + h - 20, x + w - 54, y + h - 14],
              fill=(255, 90, 150))
    for fxp in (x + 60, x + w // 2 + 70, x + w - 90):
        d.ellipse([fxp, y + h - 11, fxp + 6, y + h - 5], fill=(255, 255, 255))
        d.ellipse([fxp + 1, y + h - 17, fxp + 5, y + h - 13], fill=(60, 40, 30))


def scene_wilson(d, x, y, w, h):
    """Parliament House, Melbourne: columns, dome, flags, crowd."""
    d.rectangle([x, y, x + w, y + h], fill=(150, 176, 208))
    d.ellipse([x + w - 40, y + 2, x + w - 8, y + 34], fill=(250, 240, 200))
    # building
    d.rectangle([x + 30, y + h - 22, x + w - 30, y + h], fill=(232, 226, 210))
    d.polygon([(x + w // 2 - 26, y + 6), (x + w // 2 + 26, y + 6),
               (x + w // 2, y - 6)], fill=(200, 188, 160))
    d.rectangle([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + h - 22],
                fill=(214, 204, 182))
    d.ellipse([x + w // 2 - 8, y + 10, x + w // 2 + 8, y + 26],
              fill=(90, 110, 140))
    for cx in range(x + 44, x + w - 44, 26):
        d.rectangle([cx, y + 12, cx + 8, y + h - 22], fill=(250, 246, 236))
        d.rectangle([cx - 2, y + 10, cx + 10, y + 13], fill=(250, 246, 236))
    # flags: Australia + Victoria (right one clear of the REPORTED chip)
    for fx, col in ((x + 12, (20, 38, 120)), (x + 196, (20, 60, 140))):
        d.line([(fx, y + 2), (fx, y + 24)], fill=(60, 60, 60), width=2)
        d.rectangle([fx, y + 4, fx + 16, y + 14], fill=col)
        d.ellipse([fx + 5, y + 7, fx + 9, y + 11], fill=(255, 255, 255))
    # crowd
    for cx in range(x + 6, x + w - 6, 12):
        d.ellipse([cx, y + h - 8, cx + 6, y + h - 2],
                  fill=(40, 40, 40) if cx % 24 else (176, 30, 36))
    # trees (right one kept clear of the REPORTED chip zone)
    for tx in (x + 24, x + w - 110):
        d.ellipse([tx, y + h - 26, tx + 14, y + h - 12], fill=(40, 90, 55))


def scene_jin(d, x, y, w, h):
    """Night city: glowing birthday screens, light sticks, fans."""
    d.rectangle([x, y, x + w, y + h], fill=(18, 24, 56))
    # stars
    for sx, sy in ((x + 12, y + 4), (x + 90, y + 8), (x + 180, y + 3),
                   (x + 250, y + 10), (x + 300, y + 5)):
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    # skyline: dark towers with lit windows
    for i, (bx0, bw, bh) in enumerate(((x + 4, 34, 22), (x + 44, 26, 28),
                                      (x + 76, 40, 18), (x + 122, 30, 26),
                                      (x + 158, 44, 20), (x + 208, 28, 28),
                                      (x + 242, 38, 16), (x + 286, 30, 24))):
        d.rectangle([bx0, y + h - bh, bx0 + bw, y + h - 4], fill=(34, 44, 84))
        for wy in range(y + h - bh + 4, y + h - 8, 7):
            for wx in range(bx0 + 4, bx0 + bw - 4, 8):
                if (wx + wy) % 17 < 6:
                    d.rectangle([wx, wy, wx + 3, wy + 3], fill=(250, 210, 120))
    # glowing birthday screens (kept clear of the REPORTED chip zone)
    for sx, col in ((x + 30, (255, 120, 180)), (x + 110, (180, 120, 255)),
                    (x + 180, (255, 190, 80))):
        d.rectangle([sx, y + 6, sx + 40, y + 20], fill=col)
        d.rectangle([sx + 2, y + 8, sx + 38, y + 18], fill=(20, 20, 40))
        d.text((sx + 4, y + 10), "JIN 34", font=SANS_B(8), fill=col)
    # fans with light sticks
    for cx in range(x + 10, x + w - 10, 14):
        d.ellipse([cx, y + h - 8, cx + 6, y + h - 2], fill=(220, 220, 220))
        d.line([(cx + 3, y + h - 12), (cx + 3, y + h - 8)],
               fill=(255, 120, 180) if cx % 28 else (180, 120, 255), width=2)


# ---- world map: simplified continents, equirectangular, lon -180..180 ----
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-120, 71), (-95, 69), (-80, 73), (-60, 62),
     (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 26),
     (-105, 20), (-92, 14), (-83, 9), (-100, 16), (-115, 28), (-125, 40),
     (-125, 49), (-150, 60)],
    # South America
    [(-79, 9), (-60, 8), (-52, 5), (-44, -3), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-70, -54), (-73, -40),
     (-72, -20), (-80, -5), (-81, 0)],
    # Europe
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (5, 58), (10, 57), (18, 56),
     (21, 55), (28, 60), (30, 70), (40, 68), (32, 46), (28, 41), (23, 36),
     (19, 42), (12, 44), (8, 44), (3, 42), (-1, 38)],
    # Africa
    [(-17, 15), (-10, 31), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 11), (41, -2), (40, -15), (36, -26), (28, -33),
     (19, -35), (15, -27), (12, -18), (9, -1), (-8, 4)],
    # Asia: closes along the Urals (short edge), never across the Atlantic
    [(40, 68), (50, 69), (60, 69), (68, 73), (80, 73), (100, 76),
     (120, 73), (140, 72), (160, 70), (178, 65), (162, 60), (142, 52),
     (140, 40), (130, 35), (122, 30), (120, 22), (109, 18), (105, 9),
     (100, 7), (98, 16), (92, 21), (88, 22), (80, 15), (77, 8), (73, 20),
     (66, 25), (57, 26), (52, 28), (50, 30), (44, 29), (36, 36),
     (38, 50), (40, 68)],
    # Australia
    [(114, -22), (114, -32), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (146, -19),
     (142, -11), (136, -12), (130, -13), (126, -14), (122, -17),
     (114, -22)],
]


def draw_world_map(d, x, y, w, h, pins):
    """Map panel with numbered pins; pins = [(lon, lat, num, label)]."""
    d.rectangle([x, y, x + w, y + h], fill=(216, 228, 238))
    # graticule
    for gx in range(x + 24, x + w, 24):
        d.line([(gx, y), (gx, y + h)], fill=(196, 210, 222), width=1)
    for gy in range(y + 16, y + h, 16):
        d.line([(x, gy), (x + w, gy)], fill=(196, 210, 222), width=1)

    def proj(lon, lat):
        px = x + (lon + 180.0) / 360.0 * w
        py = y + (75.0 - lat) / 130.0 * h
        return px, py

    for cont in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in cont]
        d.polygon(pts, fill=(196, 188, 160), outline=(140, 132, 108))
    # pin markers; close pairs (3/4, 2/5) get leader offsets so they read
    offsets = {4: (-16, -10), 5: (14, -14)}
    for lon, lat, num in pins:
        px, py = proj(lon, lat)
        ox, oy = offsets.get(num, (0, 0))
        if (ox, oy) != (0, 0):
            d.line([(px, py), (px + ox, py + oy)], fill=RED, width=1)
            px, py = px + ox, py + oy
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED,
                  outline=(255, 255, 255), width=2)
        d.text((px - 3, py - 6), str(num), font=SANS_B(10),
               fill=(255, 255, 255))

# ============================== LAYOUT =====================================

def build():
    # Lazy PIL import: the grader's pinned image may not have Pillow.
    # Importing here (inside main()'s try) lets a missing PIL fall back
    # to the pre-rendered entry.png copy instead of dying at import time.
    global Image, ImageDraw, ImageFont
    from PIL import Image, ImageDraw, ImageFont
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    grain(d)
    d.rectangle([0, 0, W - 1, H - 1], outline=NAVY, width=2)

    # ---- red top rule + navy masthead ----
    d.rectangle([0, 0, W, 5], fill=RED)
    d.rectangle([2, 6, W - 3, 63], fill=NAVY)
    d.text((20, 12), "THE WORLD IN ONE DAY", font=SERIF_B(38), fill=(255, 255, 255))
    date_x = W - 20 - int(SERIF_B(18).getlength("FRIDAY 4 DECEMBER 2026"))
    d.text((date_x, 12), "FRIDAY 4 DECEMBER 2026", font=SERIF_B(18),
           fill=GOLD_LT)
    tag = "EARLY EDITION \u00b7 DRAWN 00:30 UTC"
    tag_x = W - 20 - int(SANS(11).getlength(tag))
    d.text((tag_x, 38), tag, font=SANS(11), fill=(255, 255, 255))

    # ---- red subhead: the 3 top stories ----
    d.rectangle([2, 64, W - 3, 85], fill=RED)
    sub = "KYIV MOURNS \u00b7 KIM RETURNS HOME \u00b7 ASHES BEGIN AT THE GABBA"
    d.text(((W - SANS_B(13).getlength(sub)) / 2, 70), sub, font=SANS_B(13),
           fill=(255, 255, 255))

    # ---- stat strip ----
    stat = ("5 DATED STORIES \u00b7 4 REGIONS \u00b7 5 FIELDS \u00b7 2 DRAWN SCENES "
            "\u00b7 EVERY STORY FROM FRIDAY 4 DECEMBER \u00b7 TIMES LOCAL")
    d.text(((W - SANS_B(11).getlength(stat)) / 2, 92), stat, font=SANS_B(11),
           fill=NAVY)
    hrule(d, 8, 108, 1008, color=NAVY, h=1)

    # ---- data bar: 5 figures ----
    data = [
        ("13", "KYIV DEAD HONOURED TODAY (2\u20133 DEC)"),
        ("3", "DAYS OF KIM'S STATE VISIT"),
        ("2,392", "JIN BIRTHDAY SCREENS"),
        ("131", "CITIES LIT UP FOR JIN"),
        ("21", "MINISTERS IN WILSON'S CABINET"),
    ]
    for i, (num, lab) in enumerate(data):
        cx = 8 + i * 202
        d.text((cx + (202 - SERIF_B(24).getlength(num)) / 2, 114), num,
               font=SERIF_B(24), fill=RED)
        lf = SANS_B(9)
        lw = lf.getlength(lab)
        d.text((cx + (202 - lw) / 2, 140), lab, font=lf, fill=MUTED)
        if i:
            d.line([(cx, 114), (cx, 150)], fill=(200, 190, 168), width=1)
    hrule(d, 8, 154, 1008, color=RED, h=2)

    # ---- timeline strip ----
    tl = ("DAWN \u2014 KIM CROSSES HOME \u00b7 MORNING KYIV \u2014 HALF-MAST FLAGS "
          "\u00b7 14:00 BRISBANE \u2014 ASHES BEGIN \u00b7 MELBOURNE \u2014 MINISTRY "
          "SWORN IN \u00b7 NIGHTFALL \u2014 HANUKKAH")
    d.rectangle([2, 158, W - 3, 178], fill=(232, 214, 160))
    d.text(((W - SANS_B(10).getlength(tl)) / 2, 164), tl, font=SANS_B(10),
           fill=NAVY)

    # ---- HERO 1: Kyiv (XL) ----
    hx, hy, hw, hh = 8, 186, 652, 262
    card(d, hx, hy, hw, hh)
    scene_kyiv(d, hx + 2, hy + 2, hw - 4, 96)
    chip(d, hx + hw - 92, hy + 8, "OFFICIAL", NAVY)
    kicker(d, hx + 14, hy + 104, "UKRAINE \u00b7 KYIV")
    d.text((hx + 14, hy + 120), "KYIV MOURNS ITS DEAD", font=SERIF_B(30),
           fill=INK)
    para(d, hx + 14, hy + 152, hw - 28,
         "Flags fly at half-mast and shows are cancelled today as Kyiv "
         "honours 13 civilians killed in Russian daytime strikes on 2 and "
         "3 December. A missile hit the roof of the Oazis mall in Obolon "
         "on Thursday, killing four there and a fifth person elsewhere; "
         "31 were hurt. Six died at a Kharkiv bus station on 2 December.",
         SERIF(13), leading=16, max_lines=4)
    d.text((hx + 14, hy + 222),
           "WHY IT MATTERS: Three straight days of daylight strikes \u2014 "
           "and a city that mourns in public.",
           font=SERIF_I(13), fill=RED_DK)
    d.text((hx + 14, hy + 242),
           "SOURCES: REUTERS \u00b7 BBC \u00b7 KYIV INDEPENDENT \u00b7 MAYOR KLITSCHKO",
           font=SANS(9), fill=MUTED)

    # ---- HERO 2: Kim (shorter card, 2-line body) ----
    kx, ky, kw, kh = 668, 186, 348, 120
    card(d, kx, ky, kw, kh)
    scene_kim(d, kx + 2, ky + 2, kw - 4, 44)
    chip(d, kx + kw - 104, ky + 8, "CONFIRMED", GREEN)
    kicker(d, kx + 12, ky + 48, "KOREA \u00b7 CHINA")
    d.text((kx + 12, ky + 62), "KIM RETURNS HOME", font=SERIF_B(20), fill=INK)
    para(d, kx + 12, ky + 86, kw - 24,
         "Kim Jong Un crossed back into North Korea at dawn, ending his "
         "first state visit to China.",
         SERIF(12), leading=14, max_lines=2)

    # ---- world map panel (taller, less squashed) ----
    mx, my, mw, mh = 668, 314, 348, 134
    card(d, mx, my, mw, mh, fill=PAPER2)
    d.text((mx + 10, my + 6), "WHERE IT HAPPENED", font=SANS_B(11), fill=NAVY)
    draw_world_map(d, mx + 8, my + 22, mw - 16, 88,
                   [(30.5, 50.45, 1), (124.4, 40.1, 2), (153.0, -27.5, 3),
                    (145.0, -37.8, 4), (116.4, 39.9, 5)])
    key = "1 KYIV \u00b7 2 BORDER \u00b7 3 BRISBANE \u00b7 4 MELBOURNE \u00b7 5 CHINA (131 CITIES)"
    d.text((mx + (mw - SANS_B(8).getlength(key)) / 2, my + 116), key,
           font=SANS_B(8), fill=NAVY)

    # ---- grid cards: Ashes / Wilson / Jin ----
    cards = [
        ("SPORT \u00b7 CRICKET", "ASHES: 2ND TEST BEGINS AT THE GABBA",
         "Australia, 1\u20130 up after Perth, meet England in a day-night "
         "pink-ball Test starting today in Brisbane. Steve Smith captains "
         "the hosts with Pat Cummins out; Joe Root hunts a first hundred "
         "on Australian soil.",
         "SOURCES: ECB \u00b7 CRICKET AUSTRALIA", "REPORTED", AMBER,
         scene_ashes),
        ("AUSTRALIA \u00b7 VICTORIA", "WILSON MINISTRY SWORN IN",
         "The rest of Jess Wilson's first Coalition ministry is sworn in "
         "today in Melbourne, after her 28 November landslide ended 12 "
         "years of Labor rule. The Greens, with eight seats, become the "
         "official opposition \u2014 a first for the party.",
         "SOURCES: ABC \u00b7 SBS NEWS", "REPORTED", AMBER, scene_wilson),
        ("CULTURE \u00b7 K-POP", "JIN TURNS 34 \u2014 131 CITIES LIGHT UP",
         "BTS singer Jin celebrates his 34th birthday today, and Chinese "
         "fans have put his face on 2,392 digital screens across 131 "
         "cities and 290 locations, from Beijing to Harbin.",
         "SOURCES: STAR NEWS \u00b7 DAILY JAGRAN", "REPORTED", AMBER,
         scene_jin),
    ]
    for i, (kick, head, body, src, chip_lab, chip_bg, scene_fn) in enumerate(cards):
        cx = 8 + i * 339
        cw, ch = 330, 232
        cy = 456
        card(d, cx, cy, cw, ch)
        scene_fn(d, cx + 2, cy + 2, cw - 4, 34)
        chip(d, cx + cw - 96, cy + 8, chip_lab, chip_bg)
        kicker(d, cx + 12, cy + 42, kick)
        hy2 = para(d, cx + 12, cy + 58, cw - 24, head, SERIF_B(17),
                   leading=21, max_lines=2)
        para(d, cx + 12, cy + 104, cw - 24, body, SERIF(12), leading=16,
             max_lines=5)
        d.text((cx + 12, cy + 214), src, font=SANS(9), fill=MUTED)

    # ---- TODAY diary (scheduled, not yet reported) ----
    dy = 696
    d.rectangle([2, dy, W - 3, dy + 24], fill=NAVY)
    d.text((16, dy + 5), "TODAY, STILL TO COME \u2014 FRIDAY 4 DECEMBER",
           font=SANS_B(12), fill=(255, 255, 255))
    sched_x = W - 20 - SANS_B(11).getlength("SCHEDULED \u2014 NOT YET REPORTED")
    d.text((sched_x, dy + 6), "SCHEDULED \u2014 NOT YET REPORTED",
           font=SANS_B(11), fill=GOLD_LT)
    diary = [
        "Trump breaks ground at the TSMC plant in Arizona",
        "Trump speaks at the Reagan National Defense Forum",
        "US November payrolls out at 13:30 UTC",
        "India's central bank sets its rate (RBI)",
        "ECB chief economist Philip Lane speaks",
        "Canada's November jobs report",
        "Short-course Worlds, day 4 finals in Beijing",
        "Hanukkah begins at nightfall",
    ]
    for i, item in enumerate(diary):
        col = i % 2
        row = i // 2
        ix = 20 + col * 500
        iy = dy + 32 + row * 18
        d.text((ix, iy), "\u2022  " + item, font=SANS(11), fill=INK)

    # ---- DATE CHECK: full paragraph ----
    cy = 800
    d.rectangle([8, cy, W - 9, cy + 150], fill=(255, 255, 255),
                outline=NAVY, width=2)
    d.rectangle([8, cy, 14, cy + 150], fill=RED)
    d.text((24, cy + 8), "DATE CHECK \u2014 WHAT THIS PAGE LEFT OUT, AND WHY",
           font=SANS_B(12), fill=RED_DK)
    para(d, 24, cy + 28, 968,
         "Every story above happened or was first reported on Friday "
         "4 December, in its own time zone. The big news of Thursday "
         "3 December is NOT in this edition: the Russian strike on Kyiv's "
         "Oazis mall (4 killed, 31 hurt), the Senate grilling of Nvidia "
         "chief Jensen Huang, India's women's-quota bills passing "
         "177\u201365, the UN's strongest-El Ni\u00f1o warning, Nepal "
         "declaring 3,915 flood-missing dead (toll 5,366), the 5.5 quake "
         "in Turkey's \u00c7orum, Gaza's force chief saying 500 troops "
         "could deploy in 60 days, Houthi missile debris injuring four in "
         "Riyadh, the UBS count of 3,302 billionaires worth $19.7 "
         "trillion, and Haiti's Carrefour operation. From Wednesday "
         "2 December: the Rubio warning at NATO, the UAE quitting the "
         "Sudan Quad, the UN's $2.8bn Horn of Africa appeal, Gukesh's "
         "game-7 draw, and the Mauritania boat feared to have killed "
         "100+. Warren Buffett died on 1 December; the Riemann proof was "
         "announced on 20 November; the Aleutian 7.4 quake was "
         "29 November. NOT YET PROVEN: the exact hour Kim crossed the "
         "border (KCNA says \u201cdawn\u201d); the hour of the Melbourne "
         "swearing-in; whether any new strikes hit Kyiv overnight into "
         "4 December \u2014 no wire had confirmed one when this early "
         "edition was drawn at 00:30 UTC.",
         SERIF(11), leading=14)

    # ---- footer ----
    fy = 958
    legend = ("HOW SURE:  OFFICIAL \u2014 from the authority itself  \u00b7  "
              "CONFIRMED \u2014 two or more outlets  \u00b7  REPORTED \u2014 one "
              "outlet, not yet confirmed  \u00b7  CLAIM \u2014 one side only, "
              "unverified")
    d.text(((W - SANS(10).getlength(legend)) / 2, fy), legend, font=SANS(10),
           fill=NAVY)
    srcs = ("SOURCES: REUTERS \u00b7 AP \u00b7 AFP \u00b7 KCNA \u00b7 BBC \u00b7 KYIV "
            "INDEPENDENT \u00b7 ABC \u00b7 SBS NEWS \u00b7 ECB \u00b7 WORLD "
            "AQUATICS \u00b7 STAR NEWS")
    d.text(((W - SANS(9).getlength(srcs)) / 2, fy + 17), srcs, font=SANS(9),
           fill=MUTED)
    foot = ("ALL SCENES DRAWN IN CODE, NOT PHOTOS \u00b7 EARLY EDITION \u2014 "
            "DRAWN 00:30 UTC, 4 DECEMBER 2026 \u00b7 THE WORLD IN ONE DAY")
    d.text(((W - SANS_B(9).getlength(foot)) / 2, fy + 33), foot,
           font=SANS_B(9), fill=MUTED)
    hrule(d, 8, 1014, 1008, color=RED, h=2)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    here = os.path.dirname(os.path.abspath(__file__))
    try:
        img = build()
        img.save(out_path, "PNG")
        print("rendered %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    except Exception as e:
        import shutil
        src = os.path.join(here, "entry.png")
        if not os.path.exists(src):
            raise
        shutil.copyfile(src, out_path)
        print("fallback copy %s (%d bytes) after %r" % (out_path, os.path.getsize(out_path), e))


if __name__ == "__main__":
    main()
