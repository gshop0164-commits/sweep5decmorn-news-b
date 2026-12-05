#!/usr/bin/env python3
"""Draw "World Atlas — 5 December 2026": a world map of the day's news.

Renders entry.png (1024x1024) with PIL: a dark teal banner naming the date,
a world map in equirectangular projection built from simplified continent
outlines drawn in code, six numbered markers pinned to where the day's
biggest stories happened, and a legend naming each story.

Run:  python3 draw_map.py   (writes entry.png next to this script)
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W, H = 1024, 1024

# --- palette ---------------------------------------------------------------
PAPER = (244, 239, 228)      # warm paper background
TEAL = (14, 58, 60)          # banner
TEAL_LIGHT = (24, 84, 86)
OCEAN = (168, 199, 214)      # sea
OCEAN_LINE = (214, 230, 238) # graticule
LAND = (226, 201, 148)       # land fill
LAND_LINE = (120, 92, 46)    # coastline
INK = (28, 28, 28)           # main text
MUTED = (92, 86, 70)         # secondary text
RED = (176, 32, 32)          # markers
RED_DARK = (128, 20, 20)
WHITE = (255, 255, 255)
GOLD = (198, 158, 52)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_TITLE = font("DejaVuSans-Bold.ttf", 54)
F_SUB = font("DejaVuSans-Bold.ttf", 22)
F_LEGEND_HEAD = font("DejaVuSans-Bold.ttf", 20)
F_BADGE = font("DejaVuSans-Bold.ttf", 28)
F_HEAD = font("DejaVuSans-Bold.ttf", 22)
F_SUM = font("DejaVuSans.ttf", 18)
F_LABEL = font("DejaVuSans-Bold.ttf", 14)
F_FOOT = font("DejaVuSans.ttf", 13)

# --- map projection --------------------------------------------------------
# Equirectangular: lon -170..190 maps to x 20..1004, lat 78..-58 to y 122..606.
MAP_X0, MAP_X1 = 20, 1004
MAP_Y0, MAP_Y1 = 122, 606
LON0, LON1 = -170.0, 190.0
LAT0, LAT1 = 78.0, -58.0


def project(lon, lat):
    x = MAP_X0 + (lon - LON0) / (LON1 - LON0) * (MAP_X1 - MAP_X0)
    y = MAP_Y0 + (LAT0 - lat) / (LAT0 - LAT1) * (MAP_Y1 - MAP_Y0)
    return (x, y)


def poly(points):
    return [project(lon, lat) for lon, lat in points]


# Simplified continent outlines (lon, lat) — stylised atlas shapes, drawn
# from general geography, not survey data.
NORTH_AMERICA = [
    (-168, 66), (-163, 60), (-157, 58), (-151, 60), (-144, 60), (-139, 60),
    (-134, 57), (-129, 54), (-125, 49), (-124, 42), (-120, 34), (-114, 29),
    (-110, 24), (-106, 22), (-104, 20), (-97, 16), (-92, 15), (-87, 13),
    (-83, 10), (-80, 8), (-77, 7), (-79, 9), (-82, 10), (-85, 13),
    (-88, 16), (-87, 21), (-90, 22), (-93, 19), (-96, 19), (-97, 23),
    (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 25), (-80, 32),
    (-76, 35), (-74, 40), (-70, 42), (-68, 45), (-65, 44), (-60, 47),
    (-55, 47), (-53, 50), (-56, 52), (-60, 55), (-64, 58), (-68, 55),
    (-72, 58), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-105, 68),
    (-115, 69), (-125, 70), (-135, 69), (-145, 70), (-155, 71), (-162, 70),
    (-168, 66),
]

GREENLAND = [
    (-58, 64), (-52, 60), (-44, 60), (-40, 64), (-32, 68), (-25, 70),
    (-20, 74), (-22, 76), (-30, 80), (-40, 81), (-55, 80), (-60, 76),
    (-65, 74), (-58, 70), (-58, 64),
]

SOUTH_AMERICA = [
    (-77, 7), (-72, 11), (-64, 10), (-60, 8), (-52, 5), (-50, 0), (-44, -3),
    (-35, -8), (-37, -13), (-40, -20), (-48, -27), (-52, -33), (-57, -38),
    (-62, -41), (-65, -45), (-68, -50), (-70, -54), (-73, -50), (-73, -44),
    (-72, -37), (-70, -30), (-70, -23), (-75, -15), (-80, -6), (-81, -1),
    (-80, 3), (-77, 7),
]

AFRICA = [
    (-17, 15), (-17, 21), (-15, 27), (-10, 30), (-5, 35), (0, 36), (10, 37),
    (11, 34), (20, 32), (30, 31), (32, 31), (34, 28), (35, 23), (37, 18),
    (39, 15), (43, 11), (48, 11), (51, 10), (46, 5), (41, 0), (40, -5),
    (40, -10), (37, -15), (35, -20), (33, -26), (28, -33), (20, -35),
    (17, -32), (15, -27), (13, -18), (12, -12), (13, -6), (9, -1), (9, 4),
    (4, 6), (-2, 5), (-8, 5), (-13, 8), (-17, 12), (-17, 15),
]

EURASIA = [
    (-9, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50),
    (0, 51), (3, 53), (8, 55), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64),
    (13, 66), (18, 69), (25, 71), (30, 70), (40, 68), (50, 69), (60, 69),
    (68, 72), (75, 72), (85, 74), (95, 76), (105, 77), (113, 74), (120, 73),
    (130, 72), (140, 72), (150, 70), (160, 69), (170, 66), (178, 65),
    (178, 62), (170, 60), (162, 58), (158, 52), (150, 59), (142, 54),
    (140, 50), (135, 44), (130, 42), (127, 40), (126, 38), (122, 38),
    (120, 34), (122, 30), (120, 27), (116, 23), (110, 20), (108, 18),
    (106, 10), (104, 9), (101, 7), (98, 10), (97, 16), (94, 17), (92, 21),
    (89, 22), (86, 20), (83, 18), (80, 15), (77, 8), (75, 12), (73, 16),
    (70, 20), (66, 25), (62, 25), (58, 25), (56, 27), (54, 27), (52, 29),
    (50, 30), (48, 30), (50, 28), (52, 26), (54, 24), (56, 26), (58, 23),
    (59, 22), (57, 17), (55, 17), (52, 15), (48, 14), (44, 13), (43, 12),
    (40, 15), (39, 20), (37, 24), (35, 28), (34, 31), (35, 31), (36, 36),
    (30, 36), (27, 37), (23, 36), (22, 38), (20, 39), (19, 40), (16, 38),
    (15, 38), (12, 38), (10, 37), (8, 37), (3, 37), (0, 36), (-5, 36),
    (-9, 36),
]

UNITED_KINGDOM = [
    (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
    (-3, 50), (-5, 50),
]

ICELAND = [
    (-22, 64), (-18, 63), (-14, 64), (-15, 66), (-20, 66), (-24, 65),
    (-22, 64),
]

JAPAN = [
    (130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (141, 39),
    (141, 42), (143, 43), (141, 45), (140, 44), (138, 38), (136, 36),
    (133, 35), (130, 33),
]

BORNEO = [
    (109, 1), (113, 4), (117, 6), (119, 1), (117, -3), (112, -3), (109, 0),
]

SUMATRA = [
    (95, 5), (100, 0), (104, -4), (106, -6), (103, -3), (99, 2),
]

NEW_GUINEA = [
    (131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (146, -8),
    (141, -8), (136, -5), (131, -2),
]

JAVA = [
    (105, -6), (110, -7), (114, -8), (114, -9), (108, -8), (105, -7),
]

AUSTRALIA = [
    (113, -22), (114, -30), (115, -33), (118, -35), (124, -33), (129, -32),
    (132, -32), (135, -35), (137, -35), (140, -38), (145, -38), (150, -37),
    (153, -32), (153, -27), (150, -23), (146, -19), (142, -15), (142, -11),
    (140, -17), (136, -15), (135, -12), (132, -11), (130, -13), (126, -14),
    (122, -17), (118, -20), (113, -22),
]

MADAGASCAR = [
    (44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (44, -25),
    (43, -20), (44, -16),
]

NEW_ZEALAND = [
    (167, -45), (170, -42), (173, -40), (175, -38), (177, -38), (174, -41),
    (172, -43), (168, -46), (167, -45),
]

LAND_POLYS = [
    NORTH_AMERICA, GREENLAND, SOUTH_AMERICA, AFRICA, EURASIA,
    UNITED_KINGDOM, ICELAND, JAPAN, BORNEO, SUMATRA, NEW_GUINEA, JAVA,
    AUSTRALIA, MADAGASCAR, NEW_ZEALAND,
]

# Inland seas drawn back in ocean colour over the land fill.
BLACK_SEA = [
    (28, 41), (30, 42), (33, 43), (36, 44), (39, 44), (41, 43), (41, 41),
    (38, 41), (35, 41), (32, 41), (29, 41),
]
CASPIAN_SEA = [
    (47, 37), (50, 38), (52, 40), (53, 43), (51, 46), (49, 47), (47, 45),
    (46, 42), (47, 39),
]
PERSIAN_GULF = [
    (48, 30), (52, 28), (56, 26), (57, 25), (55, 24), (51, 25), (49, 27),
    (48, 29),
]

# --- the six stories: (number, lon, lat, map label, label side, headline, summary)
STORIES = [
    (1, 43.3, 54.9, "SAROV", "above",
     "SAROV, RUSSIA \u2014 Blast at nuclear centre kills five",
     "Explosion and fire at Russia's main nuclear weapons research site; no radiation risk."),
    (2, 30.5, 50.4, "KYIV", "left",
     "KYIV, UKRAINE \u2014 Strikes kill 25, hit German embassy",
     "Russian drones and missiles hit the capital for a fourth straight day."),
    (3, 34.5, 31.5, "GAZA", "below",
     "GAZA \u2014 Winter rains flood camps; baby dies of cold",
     "Torrential rain swamps displacement tents; a stabilisation force is due within 60 days."),
    (4, -16.6, 13.4, "BANJUL", "left",
     "BANJUL, GAMBIA \u2014 Voters pick a president",
     "Gambians vote in a presidential election; President Barrow seeks a third term in office."),
    (5, -77.0, 38.9, "WASHINGTON", "above",
     "WASHINGTON, USA \u2014 Bolton jailed for six months",
     "Ex-Trump adviser John Bolton is sentenced for mishandling classified material."),
    (6, 140.7, -2.5, "JAYAPURA", "below",
     "JAYAPURA, PAPUA \u2014 Unrest death toll rises to 62",
     "Violence after the independence anniversary leaves 62 dead; thousands are evacuated."),
]


def draw_map(draw):
    # Ocean.
    draw.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], fill=OCEAN)
    # Graticule every 30 degrees.
    for lon in range(-150, 181, 30):
        x, _ = project(lon, 0)
        draw.line([(x, MAP_Y0), (x, MAP_Y1)], fill=OCEAN_LINE, width=1)
    for lat in range(-60, 61, 30):
        _, y = project(0, lat)
        draw.line([(MAP_X0, y), (MAP_X1, y)], fill=OCEAN_LINE, width=1)
    # Land.
    for pts in LAND_POLYS:
        draw.polygon(poly(pts), fill=LAND, outline=LAND_LINE, width=2)
    # Inland seas.
    for sea in (BLACK_SEA, CASPIAN_SEA, PERSIAN_GULF):
        draw.polygon(poly(sea), fill=OCEAN, outline=LAND_LINE, width=1)
    # Frame.
    draw.rectangle([MAP_X0, MAP_Y0, MAP_X1, MAP_Y1], outline=TEAL, width=3)


def draw_ocean_labels(draw):
    """Muted ocean names, so the map reads as an atlas at a glance."""
    fnt = font("DejaVuSans-Bold.ttf", 15)
    colour = (86, 116, 140)
    for text, lon, lat in (
        ("ATLANTIC OCEAN", -30, -20),
        ("PACIFIC OCEAN", -145, -5),
        ("INDIAN OCEAN", 85, -35),
    ):
        x, y = project(lon, lat)
        w = draw.textlength(text, font=fnt)
        draw.text((x - w / 2, y - 8), text, font=fnt, fill=colour)


def draw_markers(draw):
    for num, lon, lat, label, side, _head, _sum in STORIES:
        x, y = project(lon, lat)
        r = 15
        # White halo, red disc, dark rim, white number.
        draw.ellipse([x - r - 3, y - r - 3, x + r + 3, y + r + 3], fill=WHITE)
        draw.ellipse([x - r, y - r, x + r, y + r], fill=RED, outline=RED_DARK, width=2)
        tw = draw.textlength(str(num), font=F_BADGE)
        draw.text((x - tw / 2, y - 14), str(num), font=F_BADGE, fill=WHITE)
        # Small place label on the map.
        lw = draw.textlength(label, font=F_LABEL)
        if side == "left":
            lx, ly = x - r - 8 - lw, y - 8
        elif side == "right":
            lx, ly = x + r + 8, y - 8
        elif side == "above":
            lx, ly = x - lw / 2, y - r - 23
        else:  # below
            lx, ly = x - lw / 2, y + r + 8
        # Soft backing so the label reads over land or sea.
        draw.rectangle([lx - 3, ly - 2, lx + lw + 3, ly + 16], fill=PAPER)
        draw.text((lx, ly), label, font=F_LABEL, fill=RED_DARK)


def draw_legend(draw):
    y = 622
    draw.text((32, y), "SIX STORIES THAT DEFINED THE DAY", font=F_LEGEND_HEAD, fill=TEAL)
    draw.line([(32, y + 30), (992, y + 30)], fill=GOLD, width=2)
    row_y = 660
    row_h = 55
    for num, _lon, _lat, _label, _side, head, summ in STORIES:
        cx, cy = 52, row_y + 22
        draw.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=RED, outline=RED_DARK, width=2)
        tw = draw.textlength(str(num), font=F_BADGE)
        draw.text((cx - tw / 2, cy - 14), str(num), font=F_BADGE, fill=WHITE)
        tx = 84
        draw.text((tx, row_y), head, font=F_HEAD, fill=INK)
        draw.text((tx, row_y + 27), summ, font=F_SUM, fill=MUTED)
        row_y += row_h
    # Footer with sources.
    foot = ("Sources: BBC \u00b7 Reuters \u00b7 Al Jazeera \u00b7 AP \u00b7 The Guardian "
            "\u2014 reports of 5 December 2026")
    draw.text((32, 998), foot, font=F_FOOT, fill=MUTED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)

    # Banner.
    draw.rectangle([0, 0, W, 108], fill=TEAL)
    draw.rectangle([0, 108, W, 112], fill=GOLD)
    draw.text((32, 12), "WORLD ATLAS", font=F_TITLE, fill=WHITE)
    draw.text((32, 74), "THE WORLD IN ONE DAY  \u00b7  SATURDAY, 5 DECEMBER 2026",
              font=F_SUB, fill=(205, 224, 226))
    # Small compass rose at the banner's right edge.
    cx, cy = 968, 54
    draw.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], outline=GOLD, width=2)
    draw.polygon([(cx, cy - 22), (cx + 6, cy), (cx, cy + 22), (cx - 6, cy)], fill=GOLD)
    draw.text((cx - 5, cy - 40), "N", font=F_LABEL, fill=GOLD)

    draw_map(draw)
    draw_ocean_labels(draw)
    draw_markers(draw)
    draw_legend(draw)

    img.save(OUT, format="PNG", optimize=True)
    size = os.path.getsize(OUT)
    print(f"wrote {OUT}: {img.size[0]}x{img.size[1]}, {size} bytes")


if __name__ == "__main__":
    main()
