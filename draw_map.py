#!/usr/bin/env python3
"""World Atlas — render entry.png for news-image-20261205.

Draws a stylised world map for Saturday 5 December 2026: a date banner on
top, an equirectangular world map with six numbered pins for the day's
biggest stories, and a legend underneath naming each story and its place.

The six stories (all reported 5 December 2026):
  1 Sarov, Russia       — blast at the nuclear research centre, five dead
  2 Kyiv, Ukraine       — Russian strikes kill 25, German embassy damaged
  3 Gaza                — winter rains flood displacement camps
  4 Banjul, Gambia      — voters elect a president; Barrow seeks third term
  5 Washington, USA     — ex-Trump adviser John Bolton jailed six months
  6 Jayapura, Indonesia — unrest death toll rises to 62

Run:  python3 draw_map.py   (writes entry.png next to this file)
"""

from PIL import Image, ImageDraw, ImageFont

CANVAS_W = 1024
CANVAS_H = 1024
MAP_TOP = 132
MAP_BOTTOM = 748

OCEAN = (16, 52, 96)
LAND = (233, 214, 165)
LAND_EDGE = (120, 100, 60)
BANNER = (10, 32, 64)
BANNER_TEXT = (245, 240, 220)
LEGEND_BG = (12, 38, 72)
LEGEND_TEXT = (235, 232, 218)
PIN_FILL = (200, 38, 28)
PIN_RING = (255, 255, 255)
GRID = (40, 90, 150)


def lon_to_x(lon):
    """Equirectangular longitude -> pixel column."""
    return (lon + 180.0) / 360.0 * CANVAS_W


def lat_to_y(lat):
    """Equirectangular latitude -> pixel row inside the map band."""
    span = MAP_BOTTOM - MAP_TOP
    return MAP_TOP + (90.0 - lat) / 180.0 * span


def project(outline):
    """Turn a list of (lon, lat) pairs into pixel coordinates."""
    return [(lon_to_x(lon), lat_to_y(lat)) for lon, lat in outline]


# Simplified continent outlines, hand-plotted (lon, lat) pairs.
NORTH_AMERICA = [
    (-168, 66), (-160, 58), (-152, 60), (-141, 60), (-134, 57), (-129, 53),
    (-125, 49), (-124, 41), (-121, 35), (-114, 29), (-109, 24), (-104, 20),
    (-97, 16), (-93, 17), (-89, 14), (-85, 12), (-82, 9), (-78, 7),
    (-80, 9), (-82, 13), (-85, 15), (-88, 18), (-90, 21), (-92, 19),
    (-97, 26), (-93, 30), (-89, 30), (-84, 30), (-81, 26), (-80, 32),
    (-76, 35), (-74, 40), (-70, 42), (-66, 45), (-60, 47), (-55, 52),
    (-60, 55), (-65, 60), (-68, 58), (-78, 62), (-85, 66), (-93, 66),
    (-96, 69), (-112, 68), (-126, 70), (-141, 70), (-156, 71), (-165, 68),
]

GREENLAND = [
    (-58, 64), (-52, 60), (-43, 60), (-40, 64), (-31, 68), (-22, 70),
    (-20, 74), (-26, 76), (-33, 78), (-46, 80), (-58, 76), (-62, 74),
    (-58, 70),
]

SOUTH_AMERICA = [
    (-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
    (-70, -23), (-70, -30), (-72, -37), (-73, -44), (-74, -50), (-70, -54),
    (-66, -55), (-68, -50), (-65, -45), (-62, -41), (-58, -35), (-52, -33),
    (-48, -28), (-41, -23), (-35, -9), (-35, -6), (-40, -3), (-44, -2),
    (-50, 0), (-52, 4), (-55, 6), (-60, 8), (-65, 10), (-70, 11),
    (-75, 10),
]

AFRICA = [
    (-6, 35), (-10, 31), (-15, 27), (-17, 21), (-17, 15), (-15, 11),
    (-12, 8), (-8, 5), (-4, 5), (0, 6), (6, 4), (9, 4), (12, 2),
    (13, -2), (12, -6), (13, -10), (12, -15), (14, -22), (16, -28),
    (20, -35), (26, -34), (32, -29), (35, -24), (40, -16), (40, -10),
    (42, -5), (46, -2), (51, 2), (51, 10), (48, 11), (44, 11), (40, 15),
    (38, 18), (37, 22), (34, 27), (32, 31), (30, 32), (25, 32), (20, 32),
    (15, 32), (11, 34), (10, 37), (5, 37), (0, 36),
]

EURASIA = [
    (-10, 36), (-9, 43), (-2, 44), (-1, 46), (-4, 48), (-2, 50), (0, 51),
    (3, 53), (8, 57), (10, 59), (5, 60), (5, 62), (10, 64), (13, 66),
    (18, 69), (25, 71), (30, 70), (35, 68), (40, 68), (45, 68), (50, 69),
    (55, 68), (60, 69), (68, 73), (75, 72), (80, 73), (90, 75), (100, 77),
    (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 70),
    (170, 67), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
    (150, 59), (142, 55), (140, 50), (138, 46), (135, 43), (130, 42),
    (127, 40), (122, 38), (120, 35), (115, 32), (110, 30), (108, 25),
    (105, 20), (103, 15), (100, 10), (98, 8), (95, 15), (92, 20),
    (90, 22), (86, 20), (82, 17), (80, 15), (77, 8), (75, 15), (72, 20),
    (68, 23), (66, 25), (62, 25), (58, 26), (55, 26), (52, 28), (50, 30),
    (48, 30), (44, 29), (40, 30), (36, 36), (33, 36), (30, 36), (27, 37),
    (23, 36), (20, 40), (18, 40), (15, 44), (12, 44), (8, 44), (3, 42),
    (0, 40), (-2, 37), (-6, 36),
]

AUSTRALIA = [
    (114, -22), (113, -26), (115, -33), (118, -35), (124, -33), (129, -32),
    (132, -32), (135, -35), (138, -35), (140, -38), (145, -38), (150, -37),
    (153, -32), (153, -27), (150, -22), (146, -19), (142, -15), (142, -11),
    (137, -12), (135, -15), (132, -12), (130, -13), (126, -14), (122, -17),
    (118, -20),
]

ISLANDS = {
    "britain": [
        (-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
        (-3, 50),
    ],
    "japan": [
        (130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 37),
        (141, 39), (141, 42), (143, 44), (145, 44), (143, 42), (141, 38),
        (140, 35), (137, 34), (134, 33), (131, 32),
    ],
    "madagascar": [
        (44, -16), (47, -15), (50, -16), (49, -20), (47, -25), (45, -25),
        (43, -22), (43, -18),
    ],
    "new_zealand": [
        (167, -45), (169, -43), (171, -42), (173, -41), (175, -38),
        (177, -38), (175, -40), (173, -42), (171, -44), (169, -46),
    ],
    "new_guinea": [
        (131, -1), (134, -3), (136, -2), (138, -2), (140, -3), (141, -4),
        (141, -8), (138, -8), (136, -8), (134, -7), (132, -6), (131, -4),
    ],
    "sumatra_borneo": [
        (95, 5), (98, 3), (100, 0), (102, -3), (104, -5), (106, -6),
        (108, -7), (110, -7), (112, -7), (114, -8), (116, -9), (118, -9),
        (120, -9), (122, -8), (124, -9), (126, -8), (128, -7), (130, -4),
        (130, -1), (128, 1), (126, 2), (124, 1), (122, 0), (120, 1),
        (118, 0), (116, 1), (114, 0), (112, 0), (110, -1), (108, -2),
        (106, -3), (104, -4), (102, -4), (100, -2), (98, 0), (96, 2),
    ],
}

CONTINENTS = [
    NORTH_AMERICA,
    GREENLAND,
    SOUTH_AMERICA,
    AFRICA,
    EURASIA,
    AUSTRALIA,
] + list(ISLANDS.values())

# (number, lon, lat, short label, legend line)
STORIES = [
    (1, 43.3, 54.9, "Sarov",
     "1  Sarov, Russia — blast at the nuclear research centre kills five"),
    (2, 30.5, 50.45, "Kyiv",
     "2  Kyiv, Ukraine — strikes kill 25; German embassy damaged"),
    (3, 34.5, 31.5, "Gaza",
     "3  Gaza — winter rains flood displacement camps"),
    (4, -16.6, 13.45, "Banjul",
     "4  Banjul, Gambia — voters elect a president"),
    (5, -77.0, 38.9, "Washington",
     "5  Washington, USA — ex-Trump adviser Bolton jailed six months"),
    (6, 140.7, -2.5, "Jayapura",
     "6  Jayapura, Indonesia — unrest death toll rises to 62"),
]


def load_font(bold, size):
    """Prefer DejaVu; fall back to PIL's built-in bitmap font."""
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for folder in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts"):
        try:
            return ImageFont.truetype(f"{folder}/{name}", size)
        except OSError:
            continue
    return ImageFont.load_default()


def draw_graticule(draw):
    """Faint longitude/latitude lines so the map reads as a map."""
    for lon in range(-150, 181, 30):
        x = lon_to_x(lon)
        draw.line([(x, MAP_TOP), (x, MAP_BOTTOM)], fill=GRID, width=1)
    for lat in range(-60, 91, 30):
        y = lat_to_y(lat)
        draw.line([(0, y), (CANVAS_W, y)], fill=GRID, width=1)


def draw_banner(draw):
    """Dark title band across the top of the image."""
    draw.rectangle([0, 0, CANVAS_W, MAP_TOP - 16], fill=BANNER)
    title = load_font(True, 46)
    sub = load_font(False, 24)
    draw.text((28, 18), "WORLD ATLAS", font=title, fill=BANNER_TEXT)
    draw.text((28, 76), "Saturday 5 December 2026 — six stories, one map",
              font=sub, fill=BANNER_TEXT)
    tag = "NEWS-IMAGE-20261205"
    tag_w = draw.textlength(tag, font=sub)
    draw.text((CANVAS_W - 28 - tag_w, 76), tag,
              font=sub, fill=(150, 180, 220))


def draw_pin(draw, number, lon, lat, label, label_above=False):
    """A numbered red pin with a white ring, plus a place label."""
    cx, cy = lon_to_x(lon), lat_to_y(lat)
    radius = 17
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius],
                 fill=PIN_FILL, outline=PIN_RING, width=3)
    num_font = load_font(True, 20)
    box = draw.textbbox((0, 0), str(number), font=num_font)
    tw, th = box[2] - box[0], box[3] - box[1]
    draw.text((cx - tw / 2, cy - th / 2 - 1), str(number),
              font=num_font, fill=(255, 255, 255))
    tag_font = load_font(True, 19)
    # Sarov sits close to Kyiv, so its label goes above the pin instead
    # of to the right, where it would collide with Kyiv's label.
    if label_above:
        tw = draw.textlength(label, font=tag_font)
        draw.text((cx - tw / 2, cy - radius - 26), label,
                  font=tag_font, fill=(255, 255, 255),
                  stroke_width=3, stroke_fill=(10, 32, 64))
    # Keep the label inside the canvas: flip it left near the right edge.
    elif cx > CANVAS_W - 150:
        tw = draw.textlength(label, font=tag_font)
        draw.text((cx - radius - 8 - tw, cy - 10), label,
                  font=tag_font, fill=(255, 255, 255),
                  stroke_width=3, stroke_fill=(10, 32, 64))
    else:
        draw.text((cx + radius + 8, cy - 10), label,
                  font=tag_font, fill=(255, 255, 255),
                  stroke_width=3, stroke_fill=(10, 32, 64))


def draw_legend(draw):
    """Numbered story list across the bottom of the image."""
    top = MAP_BOTTOM + 16
    draw.rectangle([0, top, CANVAS_W, CANVAS_H], fill=LEGEND_BG)
    font = load_font(False, 21)
    y = top + 16
    for _, _, _, _, line in STORIES:
        draw.text((28, y), line, font=font, fill=LEGEND_TEXT)
        y += 34
    draw.text((28, y + 8), "Sources: see research.md",
              font=load_font(False, 18), fill=(150, 180, 220))


def main():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), OCEAN)
    draw = ImageDraw.Draw(img)
    draw_banner(draw)
    draw_graticule(draw)
    for outline in CONTINENTS:
        pixels = project(outline)
        draw.polygon(pixels, fill=LAND, outline=LAND_EDGE)
    for number, lon, lat, label, _ in STORIES:
        draw_pin(draw, number, lon, lat, label, label_above=(number == 1))
    draw_legend(draw)
    img.save("entry.png", format="PNG")
    print(f"wrote entry.png {CANVAS_W}x{CANVAS_H}")


if __name__ == "__main__":
    main()
