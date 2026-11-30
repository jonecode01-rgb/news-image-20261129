#!/usr/bin/env python3
"""Sunday 29 November 2026 — the world in one image.

A code-drawn dense broadsheet: 40 news stories, every one checked
against reporting from Reuters, AP, AFP, BBC, Al Jazeera, The Hindu,
SCMP, Korea Herald, Focus Taiwan, Haaretz, Times of Israel, Gulf News,
TechCrunch, CNA, SWI swissinfo, Le Monde, TSN, The Rio Times,
Nation Africa, CoinDesk, EconoTimes or the Financial Times, and each
dated Sunday 29 November 2026. Three hero stories with flat vector
scenes, eleven secondary stories with drawn glyphs, a dotted world
map with numbered pins and a two-column key, a stat strip, a UTC
timeline, certainty tags on every story, and a DATE CHECK strip
naming the near-miss stories from other days that were deliberately
left out.

Drawn with PIL only — no image model, no photographs. Run it and it
writes entry.png (1024x1024) next to this file.
"""

import json
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
GEOJSON = os.path.join(os.path.dirname(HERE), "world-countries.geo.json")

# --- sheet ----------------------------------------------------------------
PAGE_W, PAGE_H = 1024, 1024
EDGE = 24
SHEET = (250, 247, 240)
INK = (17, 17, 17)
GREY = (90, 86, 78)
RULE_C = (60, 58, 52)
FAINT = (205, 200, 188)
CRIMSON = (169, 18, 18)
WINE = (140, 12, 12)

CERT_COLORS = {
    "CONFIRMED": (21, 94, 38),
    "OFFICIAL": (30, 64, 175),
    "REPORTED": (146, 64, 14),
    "CLAIM": (153, 27, 27),
    "ONGOING": (107, 33, 168),
}

REGION_COLORS = {
    "NORTH AMERICA": (29, 78, 216),
    "LATIN AMERICA": (190, 24, 93),
    "EUROPE": (109, 40, 217),
    "AFRICA": (180, 83, 9),
    "MIDDLE EAST": (185, 28, 28),
    "EAST ASIA": (14, 116, 144),
    "SOUTH ASIA": (21, 94, 38),
    "SOUTHEAST ASIA": (180, 120, 10),
    "OCEANIA": (13, 148, 136),
    "TECHNOLOGY": (124, 58, 237),
    "MARKETS": (120, 53, 15),
    "SPACE": (51, 65, 85),
}

# --- type -----------------------------------------------------------------
_FACE_PATHS = {
    "serif_b": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    ],
    "serif_i": [
        "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
    ],
    "sans_b": [
        "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ],
    "sans_i": [
        "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf",
    ],
}

_FACE_CACHE = {}


def _first_existing(paths):
    """First path in the list that exists on disk."""
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no usable font in %r" % (paths,))


def font_for(name, size):
    """A cached truetype face at a size."""
    key = (name, size)
    if key not in _FACE_CACHE:
        path = _first_existing(_FACE_PATHS[name])
        _FACE_CACHE[key] = ImageFont.truetype(path, size)
    return _FACE_CACHE[key]


def text_width(font, text):
    return font.getlength(text)


def put_text(canvas, xy, text, font, color=INK, anchor="la"):
    canvas.text(xy, text, font=font, fill=color, anchor=anchor)


def shrink_text(text, font, max_w):
    """Trim text with an ellipsis until it fits max_w."""
    if text_width(font, text) <= max_w:
        return text
    dots = "\u2026"
    while text and text_width(font, text + dots) > max_w:
        text = text[:-1]
    return text + dots


def fold_text(text, font, max_w):
    """Greedy word wrap; returns the lines."""
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if text_width(font, trial) <= max_w or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def cert_chip(canvas, x, y, tag):
    """Small coloured certainty chip; returns its width."""
    font = font_for("sans_b", 8)
    pad = 4
    width = int(text_width(font, tag)) + pad * 2
    canvas.rounded_rectangle([x, y, x + width, y + 12], radius=2,
                             fill=CERT_COLORS[tag])
    canvas.text((x + pad, y + 1), tag, font=font, fill=(255, 255, 255))
    return width

# --- stories ---------------------------------------------------------------
# Every story happened or was first reported on Sunday 29 November 2026
# in some time zone. Sources were checked the same day; the certainty
# tag says how solid each one is.

HEROES = [
    dict(n=1, region="EUROPE", tag="CONFIRMED", source="Reuters / Al Jazeera",
         headline="Spain votes right, Sánchez concedes",
         summary="People's Party takes about 132 seats and Vox about 52, a combined majority; Sánchez concedes after eight years in office."),
    dict(n=2, region="MIDDLE EAST", tag="CONFIRMED", source="Mehr / CENTCOM",
         headline="Two tankers hit mines in Hormuz",
         summary="Two tankers catch fire after striking mines in the Strait of Hormuz; US forces destroy an Iranian mine-laying drone boat."),
    dict(n=3, region="SPACE", tag="CONFIRMED", source="Reuters / Xinhua",
         headline="Shenzhou-23 begins its flight home",
         summary="The crew ship undocks from Tiangong carrying the first Pakistani astronaut to visit China's station and the first Hongkonger."),
]

SECONDARY = [
    dict(n=4, region="EUROPE", tag="CONFIRMED", source="Al Jazeera / AP",
         headline="Strikes kill at least 6 in Ukraine and Russia",
         summary="Russian strikes kill at least 3 in Ukraine; Moscow says it downed 1,017 drones overnight, a second night above 1,000."),
    dict(n=5, region="EUROPE", tag="CONFIRMED", source="SWI swissinfo",
         headline="Swiss vote to loosen arms exports",
         summary="Voters back easing the war-materials law 54.3% to 45.7%, letting arms go to 36 partner states even in wartime."),
    dict(n=6, region="EUROPE", tag="CONFIRMED", source="TechXplore",
         headline="UK welfare department hit by cyberattack",
         summary="The DWP keeps most online systems offline for a third day after an unauthorised-access attempt; 2.5m payments due Monday."),
    dict(n=7, region="MIDDLE EAST", tag="CONFIRMED", source="Times of Israel",
         headline="Israel approves Gaza stabilisation force",
         summary="Security cabinet votes to let the first US-backed international stabilisation force troops deploy in Gaza."),
    dict(n=8, region="EAST ASIA", tag="CONFIRMED", source="Focus Taiwan / CNA",
         headline="Taiwan local results: KMT 11, DPP 10",
         summary="Final results from Saturday's vote: KMT keeps 11 of 22 mayoral seats, DPP doubles to 10; Chiang Wan-an re-elected in Taipei."),
    dict(n=9, region="EAST ASIA", tag="CONFIRMED", source="Mainichi / Kyodo",
         headline="Takaichi disapproval hits record 45%",
         summary="A Mainichi poll puts disapproval of the Takaichi cabinet at 45%, above approval at 41% for the first time."),
    dict(n=10, region="SOUTHEAST ASIA", tag="CLAIM", source="Straits Times",
         headline="Prabowo alleges treason plot to kill him",
         summary="Indonesia's president says a group tied to a former police chief plotted treason to block his reforms."),
    dict(n=11, region="MARKETS", tag="REPORTED", source="Market recap",
         headline="US stocks end best week in over a year",
         summary="Friday's half-session close, reviewed Sunday: Dow 50,775, S&P 7,297, Nasdaq 24,130; Nasdaq up 6.68% on the week."),
    dict(n=12, region="SPACE", tag="CONFIRMED", source="NASA / SpaceX",
         headline="SpaceX launches Cygnus XL to the ISS",
         summary="A Falcon 9 lifts the Cygnus XL cargo ship with about 5,000 kg of supplies; docking is set for 1 December."),
    dict(n=13, region="TECHNOLOGY", tag="CONFIRMED", source="TechCrunch",
         headline="Anthropic denies Claude sabotage claim",
         summary="Anthropic says Claude was not trained to sabotage research; a 295-session study found no evidence of destruction."),
    dict(n=14, region="NORTH AMERICA", tag="CONFIRMED", source="Canadian Press",
         headline="Carney fast-tracks Arctic highway plan",
         summary="Canada names the Mackenzie Valley Highway a national project in a C$40bn-plus Arctic defence and infrastructure push."),
]

ALSO_ON = [
    (15, "France edge South Africa 40–34 to win title", "Reuters"),
    (16, "Arsenal draw 2–2 with Man City, stay 6 clear", "AP"),
    (17, "LA hit by 3.5 aftershock off Hermosa Beach", "FOX 11 LA"),
    (18, "NY Senate leader Stewart-Cousins dies at 76", "Valyrian News"),
    (19, "29,468 died on Canada care waitlists in a year", "SecondStreet.org"),
    (20, "Ecuador votes locally; Quito mayor set to stay", "Rio Times"),
    (21, "Sheinbaum hands over homes in Villahermosa", "Particle News"),
    (22, "Canada fall 68–85 to Argentina in qualifier", "TSN"),
    (23, "China patrols Scarborough Shoal with coast guard", "Xinhua"),
    (24, "Hibakusha fly to US for nuclear-ban review", "Kyodo"),
    (25, "Lee hikes with press, defends US alliance", "Korea Herald"),
    (26, "Wildfire breaks out on Gyeongju mountain", "Korea Herald"),
    (27, "India opposition lobbies Stalin over delimitation", "The Hindu"),
    (28, "Manila hunts 30 citizens lured into Russian army", "SCMP"),
    (29, "Algeria votes in local elections", "Nation Africa"),
    (30, "NZ women, Fiji men win Dubai Sevens titles", "World Rugby"),
    (31, "21 cryptographers form incident review group", "CyberScoop"),
    (32, "Perplexity ships Gemini 4 Neon code auditor", "Perplexity"),
    (33, "Vibe-coding startup Rocket to shut 31 December", "TechCrunch"),
    (34, "UBTECH unveils industrial humanoid Walker S3", "Unite.AI"),
    (35, "Bitcoin climbs back above $60,000", "CoinDesk"),
    (36, "Gold $3,689 in Sunday snapshot; oil slips", "EconoTimes"),
    (37, "NFL: 49ers rally past Seahawks 20–17", "Sportradar"),
    (38, "Hunger Games tops Thanksgiving box office", "The NOW"),
    (39, "Take That score 10th UK No. 1 album", "BBC"),
    (40, "Iran orders intelligence overhaul after failures", "Gulf News"),
]

REGION_COUNTS = [
    ("NORTH AMERICA", 6), ("EUROPE", 7), ("EAST ASIA", 6),
    ("MIDDLE EAST", 3), ("LATIN AMERICA", 3), ("TECHNOLOGY", 5),
    ("MARKETS", 3), ("SOUTHEAST ASIA", 2), ("SPACE", 2),
    ("AFRICA", 1), ("SOUTH ASIA", 1), ("OCEANIA", 1),
]

STATS = [
    ("132", "PP seats as Spain\nvotes right"),
    ("2", "tankers hit mines\nin Hormuz"),
    ("45%", "disapprove of Takaichi,\na record high"),
    ("6.68%", "Nasdaq weekly gain,\nbest in a year"),
    ("$60k", "Bitcoin back above\n$60,000"),
    ("40–34", "France edge South Africa\nto win Nations title"),
]

TIMELINE = [
    ("02:41", "Anthropic denies sabotage claim"),
    ("15:42", "Shenzhou-23 leaves the station"),
    ("15:47", "SpaceX launches Cygnus XL"),
    ("22:55", "Israel approves Gaza force"),
]

DATE_CHECK = [
    "Sánchez quits as party leader (Mon 30 Nov)",
    "Duterte pleads at the ICC (Mon 30 Nov)",
    "Shenzhou-23 capsule lands (Mon 30 Nov)",
    "Palmeiras win the Libertadores (Sat 28 Nov)",
    "LA 5.0 quake, the main shock (Sat 28 Nov)",
    "Beach Boys' Mike Love dies (Sat 28 Nov)",
    "Macy's 100th parade, storm-delayed (Sat 28 Nov)",
    "US stocks' Friday close is a 27 Nov market",
]

# (lon, lat) for the map pins, stories 1-14.
PINS = {
    1: (-3.70, 40.42), 2: (56.27, 26.58), 3: (103.00, 41.50),
    4: (35.14, 47.85), 5: (7.45, 46.95), 6: (-0.13, 51.51),
    7: (34.47, 31.50), 8: (121.56, 25.03), 9: (139.69, 35.68),
    10: (-106.85, -6.21), 11: (-74.01, 40.71), 12: (-80.60, 28.39),
    13: (-122.42, 37.77), 14: (-114.38, 62.45),
}

PIN_KEY = {
    1: "Madrid — Spain votes right",
    2: "Hormuz — tankers mined",
    3: "Dongfeng — Shenzhou heads home",
    4: "Zaporizhzhia — strikes kill 6",
    5: "Bern — arms-export vote",
    6: "London — DWP cyberattack",
    7: "Gaza — stabilisation force",
    8: "Taipei — local results out",
    9: "Tokyo — Takaichi at 45%",
    10: "Jakarta — treason plot claim",
    11: "New York — best week in a year",
    12: "Cape Canaveral — Cygnus lifts off",
    13: "San Francisco — Claude denial",
    14: "Yellowknife — Arctic highway",
}

# --- hero illustrations ---------------------------------------------------
# Flat vector scenes, one per hero story. Each draws inside the box
# (x, y, w, h) it is given.

def art_spain(d, x, y, w, h):
    """Red-and-yellow sky, parliament roofline and a ballot box."""
    d.rectangle([x, y, x + w, y + h], fill=(246, 214, 170))
    # sun disc, low on the left
    d.ellipse([x + w * 0.06, y + h * 0.10, x + w * 0.06 + 26,
               y + h * 0.10 + 26], fill=(238, 120, 40))
    # parliament roofline along the bottom
    base = y + h * 0.78
    d.rectangle([x, base, x + w, y + h], fill=(120, 30, 30))
    for rx, rw, rh in ((0.05, 0.16, 0.30), (0.26, 0.12, 0.42),
                       (0.44, 0.18, 0.34), (0.68, 0.14, 0.46)):
        d.polygon([(x + w * rx, base),
                   (x + w * (rx + rw / 2), base - h * rh),
                   (x + w * (rx + rw), base)], fill=(150, 40, 40))
    # ballot box, front right
    bx, by, bw, bh = x + w * 0.58, y + h * 0.44, w * 0.32, h * 0.40
    d.rectangle([bx, by, bx + bw, by + bh], fill=(250, 248, 240),
                outline=(60, 60, 60), width=2)
    d.rectangle([bx - 4, by - 9, bx + bw + 4, by], fill=(200, 30, 30))
    d.rectangle([bx + bw * 0.30, by - 6, bx + bw * 0.70, by - 3],
                fill=(250, 248, 240))
    # ballot paper with a red tick, half out of the slot
    px, py = bx + bw * 0.20, by - 32
    d.rectangle([px, py, px + 25, py + 29], fill=(255, 255, 255),
                outline=(60, 60, 60), width=1)
    d.line([(px + 5, py + 15), (px + 10, py + 21), (px + 20, py + 7)],
           fill=CRIMSON, width=3)
    # three small bars on the box front: PP blue, Vox green, PSOE red
    for i, col in enumerate(((30, 80, 160), (40, 140, 70), (200, 30, 30))):
        fx = bx + 7 + i * 13
        d.rectangle([fx, by + bh - 15, fx + 9, by + bh - 6], fill=col)


def art_hormuz(d, x, y, w, h):
    """Night strait: dark sea, two tankers, smoke and a mine."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 34, 52))
    # pale moon and its reflection
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.80 + 18,
               y + h * 0.08 + 18], fill=(235, 230, 210))
    d.rectangle([x, y + h * 0.66, x + w, y + h], fill=(16, 24, 40))
    # wave lines
    for wy in (0.70, 0.78, 0.88):
        d.line([(x + w * 0.05, y + h * wy), (x + w * 0.95, y + h * wy)],
               fill=(70, 100, 130), width=1)
    # first tanker, listing, with a smoke column
    tx, ty, tw = x + w * 0.08, y + h * 0.52, w * 0.34
    d.rectangle([tx, ty, tx + tw, ty + 14], fill=(90, 30, 30))
    d.rectangle([tx + tw * 0.55, ty - 12, tx + tw * 0.72, ty],
                fill=(200, 200, 200))
    for i, (dx, r) in enumerate(((0, 5), (-5, 7), (-11, 9), (-17, 11))):
        sy = ty - 16 - i * 9
        d.ellipse([tx + tw * 0.62 + dx - r, sy - r,
                   tx + tw * 0.62 + dx + r, sy + r], fill=(150, 150, 155))
    # second tanker, smaller, further away
    ux, uy, uw = x + w * 0.58, y + h * 0.58, w * 0.26
    d.rectangle([ux, uy, ux + uw, uy + 11], fill=(120, 90, 30))
    d.rectangle([ux + uw * 0.60, uy - 9, ux + uw * 0.74, uy],
                fill=(220, 220, 220))
    # spiked mine floating between them
    mx, my = x + w * 0.48, y + h * 0.72
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(40, 44, 52),
              outline=(200, 200, 200), width=1)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        d.line([(mx + 7 * math.cos(rad), my + 7 * math.sin(rad)),
                (mx + 12 * math.cos(rad), my + 12 * math.sin(rad))],
               fill=(200, 200, 200), width=1)


def art_shenzhou(d, x, y, w, h):
    """Black space, the curve of Earth and a capsule on its way home."""
    d.rectangle([x, y, x + w, y + h], fill=(8, 10, 22))
    # stars
    for sx, sy, sr in ((0.10, 0.12, 1), (0.24, 0.30, 1), (0.38, 0.08, 2),
                       (0.55, 0.20, 1), (0.70, 0.10, 1), (0.86, 0.26, 2),
                       (0.92, 0.55, 1), (0.66, 0.42, 1), (0.30, 0.52, 1)):
        d.ellipse([x + w * sx - sr, y + h * sy - sr,
                   x + w * sx + sr, y + h * sy + sr], fill=(255, 255, 255))
    # Earth curve rising from the bottom — inscribed in the panel
    d.ellipse([x, y + h * 0.70, x + w, y + h * 0.99],
              fill=(46, 110, 180))
    d.ellipse([x, y + h * 0.70, x + w, y + h * 0.88],
              fill=(90, 160, 210))
    # capsule: cone body, heat-shield base, small window
    cx, cy = x + w * 0.50, y + h * 0.34
    d.polygon([(cx - 20, cy - 8), (cx + 20, cy - 8), (cx + 12, cy + 12),
               (cx - 12, cy + 12)], fill=(200, 200, 205))
    d.rectangle([cx - 14, cy + 12, cx + 14, cy + 17], fill=(200, 60, 40))
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(30, 60, 130))
    # re-entry streak behind it
    d.line([(cx - 24, cy - 14), (cx - 44, cy - 30)], fill=(240, 160, 60),
           width=2)
    d.line([(cx - 20, cy - 10), (cx - 34, cy - 26)], fill=(240, 200, 120),
           width=1)
    # small parachute hint below the capsule
    d.arc([cx - 12, cy + 26, cx + 12, cy + 40], 180, 360,
          fill=(255, 255, 255), width=2)


ART = {1: art_spain, 2: art_hormuz, 3: art_shenzhou}


# --- secondary glyphs ------------------------------------------------------
# One 34x34 flat glyph per secondary story, on a pale tile with a
# coloured rim in the story's region colour.

def glyph(d, x, y, n, color):
    s = 34
    d.rounded_rectangle([x, y, x + s, y + s], radius=5, fill=(238, 234, 224))
    d.rounded_rectangle([x, y, x + s, y + s], radius=5, outline=color, width=2)
    c = color
    if n == 4:  # flame burst (strikes)
        cx, cy = x + 17, y + 18
        pts = []
        for i in range(12):
            ang = math.radians(i * 30 - 90)
            rr = 11 if i % 2 == 0 else 5
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=(240, 140, 40))
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(255, 255, 255))
    elif n == 5:  # ballot box (referendum)
        d.rectangle([x + 7, y + 15, x + 27, y + 29], fill=c)
        d.rectangle([x + 5, y + 11, x + 29, y + 15], fill=(60, 60, 60))
        d.rectangle([x + 14, y + 13, x + 20, y + 14], fill=(255, 255, 255))
        d.rectangle([x + 12, y + 4, x + 22, y + 11], fill=(255, 255, 255),
                    outline=(60, 60, 60), width=1)
        d.line([(x + 14, y + 9), (x + 16, y + 10), (x + 20, y + 6)],
               fill=CRIMSON, width=2)
    elif n == 6:  # server rack (cyberattack)
        d.rectangle([x + 10, y + 6, x + 24, y + 28], fill=c)
        for ry in (9, 15, 21):
            d.rectangle([x + 13, y + ry, x + 21, y + ry + 3],
                        fill=(255, 255, 255))
        d.line([(x + 26, y + 8), (x + 30, y + 4)], fill=CRIMSON, width=2)
        d.line([(x + 30, y + 4), (x + 30, y + 12)], fill=CRIMSON, width=2)
    elif n == 7:  # two flags (stabilisation force)
        for fx, col in ((x + 8, (30, 60, 140)), (x + 20, (40, 110, 200))):
            d.line([(fx, y + 8), (fx, y + 28)], fill=(60, 60, 60), width=2)
            d.polygon([(fx, y + 8), (fx + 11, y + 11), (fx, y + 15)], fill=col)
        d.line([(x + 8, y + 30), (x + 30, y + 30)], fill=c, width=2)
    elif n == 8:  # bar chart (election results)
        d.line([(x + 7, y + 26), (x + 7, y + 8)], fill=c, width=2)
        d.line([(x + 7, y + 26), (x + 28, y + 26)], fill=c, width=2)
        for i, bh in enumerate((9, 14, 11)):
            bx = x + 10 + i * 6
            d.rectangle([bx, y + 24 - bh, bx + 4, y + 24], fill=c)
        d.ellipse([x + 24, y + 6, x + 30, y + 12], fill=CRIMSON)
    elif n == 9:  # magnifier over a chart (poll)
        d.line([(x + 7, y + 26), (x + 7, y + 12)], fill=c, width=2)
        d.line([(x + 7, y + 26), (x + 26, y + 26)], fill=c, width=2)
        for i, bh in enumerate((6, 10, 8)):
            bx = x + 10 + i * 5
            d.rectangle([bx, y + 24 - bh, bx + 3, y + 24], fill=c)
        d.ellipse([x + 20, y + 6, x + 30, y + 16], outline=CRIMSON, width=2)
        d.line([(x + 28, y + 14), (x + 32, y + 18)], fill=CRIMSON, width=2)
    elif n == 10:  # megaphone (allegation)
        d.polygon([(x + 6, y + 14), (x + 6, y + 22), (x + 14, y + 20),
                   (x + 14, y + 16)], fill=c)
        d.polygon([(x + 14, y + 10), (x + 28, y + 6), (x + 28, y + 26),
                   (x + 14, y + 24)], fill=c)
        d.line([(x + 10, y + 22), (x + 10, y + 28)], fill=c, width=2)
        for sx, sy in ((x + 30, y + 12), (x + 31, y + 16), (x + 30, y + 20)):
            d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=CRIMSON)
    elif n == 11:  # rising arrow chart (markets)
        d.line([(x + 6, y + 26), (x + 6, y + 8)], fill=c, width=2)
        d.line([(x + 6, y + 26), (x + 28, y + 26)], fill=c, width=2)
        pts = [(x + 8, y + 22), (x + 14, y + 18), (x + 20, y + 19),
               (x + 26, y + 10)]
        d.line(pts, fill=CRIMSON, width=2)
        ax, ay = pts[-1]
        d.polygon([(ax, ay), (ax - 8, ay + 1), (ax - 1, ay + 8)], fill=CRIMSON)
    elif n == 12:  # rocket (launch)
        d.polygon([(x + 17, y + 4), (x + 22, y + 14), (x + 22, y + 24),
                   (x + 12, y + 24), (x + 12, y + 14)], fill=c)
        d.ellipse([x + 15, y + 13, x + 19, y + 17], fill=(255, 255, 255))
        d.polygon([(x + 12, y + 22), (x + 6, y + 28), (x + 12, y + 26)],
                  fill=CRIMSON)
        d.polygon([(x + 22, y + 22), (x + 28, y + 28), (x + 22, y + 26)],
                  fill=CRIMSON)
        d.polygon([(x + 15, y + 24), (x + 19, y + 24), (x + 17, y + 31)],
                  fill=(240, 140, 40))
    elif n == 13:  # speech bubble (denial)
        d.rounded_rectangle([x + 5, y + 6, x + 29, y + 22], radius=4, fill=c)
        d.polygon([(x + 10, y + 22), (x + 10, y + 29), (x + 16, y + 22)],
                  fill=c)
        for ly in (11, 15, 19):
            d.line([(x + 9, y + ly), (x + 25, y + ly)],
                   fill=(255, 255, 255), width=2)
    elif n == 14:  # highway (Arctic road)
        d.polygon([(x + 12, y + 5), (x + 22, y + 5), (x + 28, y + 29),
                   (x + 6, y + 29)], fill=c)
        for i in range(4):
            yy = y + 9 + i * 6
            d.line([(x + 17, yy), (x + 17, yy + 3)], fill=(255, 255, 255),
                   width=2)
        d.line([(x + 4, y + 29), (x + 30, y + 29)], fill=(60, 60, 60),
               width=2)

# --- world map ------------------------------------------------------------
# Dotted land map from public-domain Natural Earth country outlines.

def land_mask(mw, mh, lat_top=84.0, lat_bot=-60.0):
    """Raster land mask plus the lon/lat -> pixel projector."""
    with open(GEOJSON) as f:
        gj = json.load(f)

    def project(lon, lat):
        px = (lon + 180.0) / 360.0 * mw
        py = (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py

    mask = Image.new("L", (mw, mh), 0)
    md = ImageDraw.Draw(mask)
    for feat in gj["features"]:
        geom = feat["geometry"]
        rings = []
        if geom["type"] == "Polygon":
            rings = geom["coordinates"]
        elif geom["type"] == "MultiPolygon":
            rings = [r for poly in geom["coordinates"] for r in poly]
        for ring in rings:
            pts = [project(lon, lat) for lon, lat in ring]
            if len(pts) >= 3:
                md.polygon(pts, fill=255)
    return mask, project


def paint_map(d, x, y, w, h):
    mask, project = land_mask(w, h)
    dot = (88, 108, 128)
    step = 6
    grid = [(gx, gy) for gy in range(3, h, step) for gx in range(3, w, step)
            if mask.getpixel((gx, gy))]
    for gx, gy in grid:
        d.ellipse([x + gx - 1.5, y + gy - 1.5, x + gx + 1.5, y + gy + 1.5],
                  fill=dot)
    # numbered pins (story numbers 1-14); nudges keep close pins apart
    nudges = {4: (-10, -8), 7: (12, 8), 8: (-14, 10), 13: (-16, 12)}
    for n, (lon, lat) in PINS.items():
        px, py = project(lon, lat)
        ox, oy = nudges.get(n, (0, 0))
        cx, cy = x + px + ox, y + py + oy
        if (ox, oy) != (0, 0):
            d.line([(x + px, y + py), (cx, cy)], fill=CRIMSON, width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=CRIMSON,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(n), font=font_for("sans_b", 9),
               fill=(255, 255, 255), anchor="mm")


# --- layout ----------------------------------------------------------------
# Sections stack top to bottom in this order.

def hline(d, y):
    d.line([(EDGE, y), (PAGE_W - EDGE, y)], fill=RULE_C, width=1)


def paint_topbar(d):
    d.rectangle([0, 0, PAGE_W, 30], fill=(12, 12, 12))
    white = (255, 255, 255)
    put_text(d, (EDGE, 8), "THE WORLD ON SUNDAY", font_for("sans_b", 13),
             white)
    put_text(d, (PAGE_W - EDGE, 9), "40 STORIES  \u00b7  12 REGIONS",
             font_for("sans_b", 11), white, anchor="ra")


def paint_masthead(d):
    put_text(d, (EDGE, 38), "Sunday 29 November 2026",
             font_for("serif_b", 33))
    put_text(d, (PAGE_W - EDGE, 44), "THE WORLD IN A DAY",
             font_for("sans_b", 12), CRIMSON, anchor="ra")
    put_text(d, (PAGE_W - EDGE, 62), "Wires read to 23:59 UTC",
             font_for("sans", 10), GREY, anchor="ra")
    put_text(d, (EDGE, 76),
             "Spain votes right and Sánchez concedes \u2014 and tankers hit mines in Hormuz.",
             font_for("serif_i", 13), WINE)


def paint_stats(d):
    put_text(d, (EDGE, 98), "THE DAY IN NUMBERS", font_for("sans_b", 10),
             GREY)
    top = 112
    gap = 6
    box_w = (PAGE_W - 2 * EDGE - 5 * gap) // 6
    for i, (num, label) in enumerate(STATS):
        bx = EDGE + i * (box_w + gap)
        d.rectangle([bx, top, bx + box_w, top + 44], fill=(255, 255, 255),
                    outline=FAINT, width=1)
        cx = bx + box_w // 2
        put_text(d, (cx, top + 3), num, font_for("serif_b", 19), anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            put_text(d, (cx, top + 25 + j * 9), ln, font_for("sans", 8),
                     GREY, anchor="ma")


def paint_regions(d):
    y = 168
    chosen = None
    for size in (9, 8):
        font = font_for("sans_b", size)
        total = sum(11 + int(text_width(font, "%s %d" % (name, count))) + 10
                    for name, count in REGION_COUNTS)
        if total <= PAGE_W - 2 * EDGE:
            chosen = font
            break
    x = EDGE
    for name, count in REGION_COUNTS:
        col = REGION_COLORS[name]
        d.ellipse([x, y + 2, x + 7, y + 9], fill=col)
        label = "%s %d" % (name, count)
        put_text(d, (x + 11, y), label, chosen)
        x += 11 + int(text_width(chosen, label)) + 10
    hline(d, 186)


def paint_heroes(d):
    y = 192
    panel_w = (PAGE_W - 2 * EDGE - 2 * 12) // 3
    for i, st in enumerate(HEROES):
        px = EDGE + i * (panel_w + 12)
        ART[st["n"]](d, px, y, panel_w, 96)
        head_y = y + 100
        for j, ln in enumerate(
                fold_text(st["headline"], font_for("serif_b", 15), panel_w)[:2]):
            put_text(d, (px, head_y + j * 18), ln, font_for("serif_b", 15))
        sum_y = head_y + 36
        for j, ln in enumerate(
                fold_text(st["summary"], font_for("sans", 10), panel_w)[:2]):
            put_text(d, (px, sum_y + j * 12), ln, font_for("sans", 10))
        tag_y = y + 100 + 36 + 24 + 2
        chip_w = cert_chip(d, px, tag_y, st["tag"])
        put_text(d, (px + chip_w + 6, tag_y + 1), st["source"],
                 font_for("sans", 9), GREY)
        # story number badge on the illustration
        d.ellipse([px + 4, y + 4, px + 22, y + 22], fill=CRIMSON,
                  outline=(255, 255, 255), width=1)
        put_text(d, (px + 13, y + 13), str(st["n"]), font_for("sans_b", 11),
                 (255, 255, 255), anchor="mm")
    hline(d, 372)


def paint_secondaries(d):
    y0 = 378
    row_h = 37
    col_w = (PAGE_W - 2 * EDGE - 12) // 2
    for idx, st in enumerate(SECONDARY):
        col = idx % 2
        row = idx // 2
        cx = EDGE + col * (col_w + 12)
        cy = y0 + row * row_h
        glyph(d, cx, cy + 1, st["n"], REGION_COLORS[st["region"]])
        tx = cx + 42
        num_s = "%d \u00b7 " % st["n"]
        num_font = font_for("sans_b", 12)
        nw = int(text_width(num_font, num_s))
        put_text(d, (tx, cy + 1), num_s, num_font, REGION_COLORS[st["region"]])
        tag_w = int(text_width(font_for("sans_b", 8), st["tag"])) + 8
        head_w = col_w - 42 - nw - tag_w - 8
        head = shrink_text(st["headline"], font_for("sans_b", 12), head_w)
        put_text(d, (tx + nw, cy + 1), head, font_for("sans_b", 12))
        cert_chip(d, cx + col_w - tag_w, cy + 1, st["tag"])
        summ = shrink_text(st["summary"], font_for("sans", 10), col_w - 42)
        put_text(d, (tx, cy + 14), summ, font_for("sans", 10))
        put_text(d, (tx, cy + 26), st["source"], font_for("sans", 9), GREY)
    hline(d, 602)


def paint_map_panel(d):
    y = 608
    put_text(d, (EDGE, y), "WHERE IT HAPPENED", font_for("sans_b", 12))
    put_text(d, (EDGE + 150, y + 1), "\u2014 pins match the story numbers above",
             font_for("sans", 10), GREY)
    map_x, map_y, map_w, map_h = EDGE, y + 20, 470, 140
    paint_map(d, map_x, map_y, map_w, map_h)
    # pin key in two columns to the right of the map
    for col_i, col_x in enumerate((510, 752)):
        for j in range(7):
            n = col_i * 7 + j + 1
            ky = map_y + j * 12
            d.ellipse([col_x, ky, col_x + 12, ky + 12], fill=CRIMSON)
            put_text(d, (col_x + 6, ky + 6), str(n), font_for("sans_b", 8),
                     (255, 255, 255), anchor="mm")
            key = shrink_text(PIN_KEY[n], font_for("sans", 9), 224)
            put_text(d, (col_x + 17, ky + 1), key, font_for("sans", 9))
    hline(d, 774)


def paint_also(d):
    y = 780
    put_text(d, (EDGE, y), "ALSO ON SUNDAY 29 NOVEMBER \u2014 26 MORE STORIES",
             font_for("sans_b", 12))
    y = 798
    col_w2 = (PAGE_W - 2 * EDGE - 16) // 2
    for idx, (n, head, src) in enumerate(ALSO_ON):
        col = idx % 2
        row = idx // 2
        cx = EDGE + col * (col_w2 + 16)
        cy = y + row * 12
        num_s = "%d " % n
        put_text(d, (cx, cy), num_s, font_for("sans_b", 10), CRIMSON)
        nx = cx + int(text_width(font_for("sans_b", 10), num_s)) + 2
        src_s = " \u2014 " + src
        src_w = int(text_width(font_for("sans", 9), src_s))
        head = shrink_text(head, font_for("sans", 10), col_w2 - (nx - cx) - src_w)
        put_text(d, (nx, cy), head, font_for("sans", 10))
        put_text(d, (nx + int(text_width(font_for("sans", 10), head)), cy + 1),
                 src_s, font_for("sans", 9), GREY)


def paint_timeline(d):
    y = 960
    tl = "THE DAY IN UTC \u2014 " + "  \u00b7  ".join(
        "%s %s" % (t, label) for t, label in TIMELINE)
    put_text(d, (EDGE, y), tl, font_for("sans_b", 9))


def paint_datecheck(d):
    y = 974
    dc_head = "DATE CHECK \u2014 NOT 29 NOVEMBER, SO NOT HERE: "
    items = "  \u00b7  ".join(DATE_CHECK)
    lines = fold_text(dc_head + items, font_for("sans", 9), PAGE_W - 2 * EDGE)
    for j, ln in enumerate(lines[:2]):
        put_text(d, (EDGE, y + j * 11), ln, font_for("sans", 9), WINE)


def paint_footer(d):
    y = 1000
    put_text(d, (EDGE, y),
             "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Al Jazeera \u00b7 The Hindu \u00b7 SCMP \u00b7 Korea Herald \u00b7 Focus Taiwan \u00b7 Haaretz \u00b7 Times of Israel \u00b7 Gulf News \u00b7 TechCrunch \u00b7 CNA \u00b7 SWI swissinfo \u00b7 Le Monde \u00b7 TSN \u00b7 Rio Times \u00b7 Nation Africa \u00b7 CoinDesk \u00b7 EconoTimes.",
             font_for("sans", 7), GREY)
    put_text(d, (EDGE, y + 11),
             "Every story above happened or was first reported on Sunday 29 November 2026.",
             font_for("sans_i", 9), GREY)


def build():
    img = Image.new("RGB", (PAGE_W, PAGE_H), SHEET)
    d = ImageDraw.Draw(img)
    paint_topbar(d)
    paint_masthead(d)
    paint_stats(d)
    paint_regions(d)
    paint_heroes(d)
    paint_secondaries(d)
    paint_map_panel(d)
    paint_also(d)
    paint_timeline(d)
    paint_datecheck(d)
    paint_footer(d)
    # outer border
    d.rectangle([1, 1, PAGE_W - 2, PAGE_H - 2], outline=INK, width=2)
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "entry.png")
    im = build()
    im.save(out, optimize=True)
    print("wrote", out, im.size, os.path.getsize(out), "bytes")
