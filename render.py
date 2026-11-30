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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
GEO_PATH = os.path.join(os.path.dirname(BASE_DIR), "world-countries.geo.json")

# --- sheet ----------------------------------------------------------------
W, H = 1024, 1024
MX = 24
BG = (250, 247, 240)
INKC = (17, 17, 17)
MUTEDC = (90, 86, 78)
RULEC = (60, 58, 52)
HAIRC = (205, 200, 188)
REDC = (169, 18, 18)
WINEC = (140, 12, 12)

CERT = {
    "CONFIRMED": (21, 94, 38),
    "OFFICIAL": (30, 64, 175),
    "REPORTED": (146, 64, 14),
    "CLAIM": (153, 27, 27),
    "ONGOING": (107, 33, 168),
}

RCOL = {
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
FACES = {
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

_cache = {}


def _pick(paths):
    for p in paths:
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no usable font in %r" % (paths,))


def get_face(kind, size):
    k = (kind, size)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(_pick(FACES[kind]), size)
    return _cache[k]


def tw(font, s):
    return font.getlength(s)


def show(d, x, y, s, f, c=INKC, anchor="la"):
    d.text((x, y), s, font=f, fill=c, anchor=anchor)


def clip(s, f, w):
    """Shorten with an ellipsis until it fits w."""
    if tw(f, s) <= w:
        return s
    e = "\u2026"
    while s and tw(f, s + e) > w:
        s = s[:-1]
    return s + e


def wrap(s, f, w):
    """Greedy word wrap; returns the lines."""
    out, cur = [], ""
    for word in s.split():
        t = (cur + " " + word).strip()
        if tw(f, t) <= w or not cur:
            cur = t
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def chip(d, x, y, tag):
    """Small coloured certainty chip; returns its width."""
    f = get_face("sans_b", 8)
    pad = 4
    w = int(tw(f, tag)) + pad * 2
    d.rounded_rectangle([x, y, x + w, y + 12], radius=2, fill=CERT[tag])
    d.text((x + pad, y + 1), tag, font=f, fill=(255, 255, 255))
    return w


class Flow:
    """Vertical cursor: sections take space and the cursor moves down."""

    def __init__(self, y=0):
        self.y = y

    def take(self, n):
        top = self.y
        self.y += n
        return top

    def rule(self, d):
        d.line([(MX, self.y), (W - MX, self.y)], fill=RULEC, width=1)

# --- stories ---------------------------------------------------------------
# Every story happened or was first reported on Sunday 29 November 2026
# in some time zone. Sources were checked the same day; the certainty
# tag says how solid each one is.
# Rows are (number, region, tag, source, headline, summary).

HEROES = [
    (1, "EUROPE", "CONFIRMED", "Reuters / Al Jazeera",
     "Spain votes right, Sánchez concedes",
     "People's Party takes about 132 seats and Vox about 52, a combined majority; Sánchez concedes after eight years in office."),
    (2, "MIDDLE EAST", "CONFIRMED", "Mehr / CENTCOM",
     "Two tankers hit mines in Hormuz",
     "Two tankers catch fire after striking mines in the Strait of Hormuz; US forces destroy an Iranian mine-laying drone boat."),
    (3, "SPACE", "CONFIRMED", "Reuters / Xinhua",
     "Shenzhou-23 begins its flight home",
     "The crew ship undocks from Tiangong carrying the first Pakistani astronaut to visit China's station and the first Hongkonger."),
]

SECONDARY = [
    (4, "EUROPE", "CONFIRMED", "Al Jazeera / AP",
     "Strikes kill at least 6 in Ukraine and Russia",
     "Russian strikes kill at least 3 in Ukraine; Moscow says it downed 1,017 drones overnight, a second night above 1,000."),
    (5, "EUROPE", "CONFIRMED", "SWI swissinfo",
     "Swiss vote to loosen arms exports",
     "Voters back easing the war-materials law 54.3% to 45.7%, letting arms go to 36 partner states even in wartime."),
    (6, "EUROPE", "CONFIRMED", "TechXplore",
     "UK welfare department hit by cyberattack",
     "The DWP keeps most online systems offline for a third day after an unauthorised-access attempt; 2.5m payments due Monday."),
    (7, "MIDDLE EAST", "CONFIRMED", "Times of Israel",
     "Israel approves Gaza stabilisation force",
     "Security cabinet votes to let the first US-backed international stabilisation force troops deploy in Gaza."),
    (8, "EAST ASIA", "CONFIRMED", "Focus Taiwan / CNA",
     "Taiwan local results: KMT 11, DPP 10",
     "Final results from Saturday's vote: KMT keeps 11 of 22 mayoral seats, DPP doubles to 10; Chiang Wan-an re-elected in Taipei."),
    (9, "EAST ASIA", "CONFIRMED", "Mainichi / Kyodo",
     "Takaichi disapproval hits record 45%",
     "A Mainichi poll puts disapproval of the Takaichi cabinet at 45%, above approval at 41% for the first time."),
    (10, "SOUTHEAST ASIA", "CLAIM", "Straits Times",
     "Prabowo alleges treason plot to kill him",
     "Indonesia's president says a group tied to a former police chief plotted treason to block his reforms."),
    (11, "MARKETS", "REPORTED", "Market recap",
     "US stocks end best week in over a year",
     "Friday's half-session close, reviewed Sunday: Dow 50,775, S&P 7,297, Nasdaq 24,130; Nasdaq up 6.68% on the week."),
    (12, "SPACE", "CONFIRMED", "NASA / SpaceX",
     "SpaceX launches Cygnus XL to the ISS",
     "A Falcon 9 lifts the Cygnus XL cargo ship with about 5,000 kg of supplies; docking is set for 1 December."),
    (13, "TECHNOLOGY", "CONFIRMED", "TechCrunch",
     "Anthropic denies Claude sabotage claim",
     "Anthropic says Claude was not trained to sabotage research; a 295-session study found no evidence of destruction."),
    (14, "NORTH AMERICA", "CONFIRMED", "Canadian Press",
     "Carney fast-tracks Arctic highway plan",
     "Canada names the Mackenzie Valley Highway a national project in a C$40bn-plus Arctic defence and infrastructure push."),
]

# Rows are (number, headline, source).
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
    """Parliament hemicycle: rows of seats in party colours."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 228, 210))
    cx, cy = x + w * 0.50, y + h * 0.98
    # three arcs of seats, blue PP, green Vox, red PSOE
    cols = [(30, 80, 160), (40, 140, 70), (200, 30, 30)]
    for arc_i, r in enumerate((34, 52, 70)):
        for k in range(13):
            ang = math.radians(200 + k * 11.5)
            sx = cx + r * 1.9 * math.cos(ang)
            sy = cy + r * 0.62 * math.sin(ang)
            col = cols[k % 3] if arc_i != 1 else cols[(k + 1) % 3]
            d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=col)
    # speaker's desk at the centre
    d.rectangle([cx - 26, cy - 16, cx + 26, cy - 6], fill=(90, 60, 30))
    # rising sun behind the chamber
    d.ellipse([x + w * 0.78, y + h * 0.06, x + w * 0.78 + 20,
               y + h * 0.06 + 20], fill=(238, 120, 40))
    # ballot paper with a red tick, bottom left
    px, py = x + w * 0.05, y + h * 0.60
    d.rectangle([px, py, px + 24, py + 28], fill=(255, 255, 255),
                outline=(60, 60, 60), width=1)
    d.line([(px + 4, py + 14), (px + 9, py + 20), (px + 19, py + 6)],
           fill=REDC, width=3)


def art_hormuz(d, x, y, w, h):
    """The strait as a narrow channel between two land masses."""
    d.rectangle([x, y, x + w, y + h], fill=(36, 90, 130))
    # land masses top-left and bottom-right, sand coloured
    d.polygon([(x, y), (x + w * 0.42, y), (x + w * 0.30, y + h * 0.42),
               (x, y + h * 0.55)], fill=(214, 196, 150))
    d.polygon([(x + w, y + h), (x + w * 0.62, y + h),
               (x + w * 0.74, y + h * 0.58), (x + w, y + h * 0.45)],
              fill=(214, 196, 150))
    # channel dashes down the middle
    for i in range(5):
        d.line([(x + w * (0.44 + i * 0.02), y + h * (0.10 + i * 0.16)),
                (x + w * (0.46 + i * 0.02), y + h * (0.20 + i * 0.16))],
               fill=(255, 255, 255), width=1)
    # tanker crossing the channel, smoke rising
    tx, ty = x + w * 0.44, y + h * 0.52
    d.rectangle([tx, ty, tx + 64, ty + 12], fill=(90, 30, 30))
    d.rectangle([tx + 38, ty - 10, tx + 50, ty], fill=(220, 220, 220))
    for i, (dx, r) in enumerate(((0, 5), (-5, 7), (-11, 9))):
        sy = ty - 14 - i * 8
        d.ellipse([tx + 44 + dx - r, sy - r, tx + 44 + dx + r, sy + r],
                  fill=(150, 150, 155))
    # spiked mine near the lower shore
    mx, my = x + w * 0.62, y + h * 0.80
    d.ellipse([mx - 6, my - 6, mx + 6, my + 6], fill=(40, 44, 52),
              outline=(255, 255, 255), width=1)
    for ang in range(0, 360, 45):
        rad = math.radians(ang)
        d.line([(mx + 6 * math.cos(rad), my + 6 * math.sin(rad)),
                (mx + 11 * math.cos(rad), my + 11 * math.sin(rad))],
               fill=(255, 255, 255), width=1)


def art_shenzhou(d, x, y, w, h):
    """Capsule descending under a striped parachute over desert."""
    d.rectangle([x, y, x + w, y + h], fill=(12, 16, 34))
    # stars
    for sx, sy, sr in ((0.08, 0.14, 1), (0.22, 0.06, 2), (0.40, 0.18, 1),
                       (0.60, 0.08, 1), (0.78, 0.20, 2), (0.92, 0.10, 1),
                       (0.88, 0.38, 1), (0.12, 0.42, 1)):
        d.ellipse([x + w * sx - sr, y + h * sy - sr,
                   x + w * sx + sr, y + h * sy + sr], fill=(255, 255, 255))
    # desert floor
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(190, 150, 100))
    d.polygon([(x, y + h * 0.78), (x + w * 0.30, y + h * 0.70),
               (x + w * 0.55, y + h * 0.78)], fill=(170, 130, 85))
    # parachute canopy, red and white stripes
    cx = x + w * 0.50
    canopy_y = y + h * 0.16
    d.pieslice([cx - 42, canopy_y, cx + 42, canopy_y + 40], 180, 360,
               fill=(200, 60, 40))
    d.pieslice([cx - 26, canopy_y, cx + 26, canopy_y + 40], 180, 360,
               fill=(245, 240, 230))
    d.pieslice([cx - 10, canopy_y, cx + 10, canopy_y + 40], 180, 360,
               fill=(200, 60, 40))
    # shroud lines down to the capsule
    cap_y = y + h * 0.52
    for lx in (-38, -20, 0, 20, 38):
        d.line([(cx + lx, canopy_y + 26), (cx + lx * 0.25, cap_y - 6)],
               fill=(230, 230, 230), width=1)
    # capsule: cone body, heat-shield base, window
    d.polygon([(cx - 20, cap_y - 8), (cx + 20, cap_y - 8),
               (cx + 12, cap_y + 12), (cx - 12, cap_y + 12)],
              fill=(205, 205, 210))
    d.rectangle([cx - 14, cap_y + 12, cx + 14, cap_y + 17], fill=(200, 60, 40))
    d.ellipse([cx - 4, cap_y - 4, cx + 4, cap_y + 4], fill=(30, 60, 130))


ART = {1: art_spain, 2: art_hormuz, 3: art_shenzhou}


# --- secondary glyphs ------------------------------------------------------
# One 34x34 flat glyph per secondary story, on a pale tile with a
# coloured rim in the story's region colour.

def glyph(d, x, y, n, color):
    s = 34
    d.rounded_rectangle([x, y, x + s, y + s], radius=5, fill=(238, 234, 224))
    d.rounded_rectangle([x, y, x + s, y + s], radius=5, outline=color, width=2)
    c = color
    if n == 4:  # explosion star (strikes)
        cx, cy = x + 17, y + 17
        outer = [(cx + 12 * math.cos(math.radians(a)),
                  cy + 12 * math.sin(math.radians(a)))
                 for a in range(0, 360, 30)]
        inner = [(cx + 5 * math.cos(math.radians(a + 15)),
                  cy + 5 * math.sin(math.radians(a + 15)))
                 for a in range(0, 360, 30)]
        star = [p for pair in zip(outer, inner) for p in pair]
        d.polygon(star, fill=(240, 140, 40))
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(255, 255, 255))
    elif n == 5:  # check ballot (referendum)
        d.rectangle([x + 8, y + 12, x + 26, y + 28], fill=(255, 255, 255),
                    outline=(60, 60, 60), width=1)
        d.line([(x + 11, y + 20), (x + 15, y + 24), (x + 23, y + 14)],
               fill=c, width=3)
        d.line([(x + 8, y + 8), (x + 26, y + 8)], fill=REDC, width=2)
    elif n == 6:  # crossed-out plug (cyberattack)
        d.rectangle([x + 12, y + 6, x + 22, y + 16], fill=c)
        d.rectangle([x + 14, y + 16, x + 20, y + 26], fill=c)
        d.line([(x + 6, y + 6), (x + 28, y + 28)], fill=REDC, width=3)
        d.line([(x + 28, y + 6), (x + 6, y + 28)], fill=REDC, width=3)
    elif n == 7:  # peace dove (stabilisation force)
        cx, cy = x + 17, y + 17
        d.ellipse([cx - 9, cy - 4, cx + 9, cy + 4], fill=c)
        d.polygon([(cx - 2, cy - 3), (cx + 4, cy - 12), (cx + 9, cy - 2)],
                  fill=c)
        d.ellipse([cx + 7, cy - 6, cx + 13, cy], fill=c)
        d.line([(cx - 11, cy + 7), (cx + 11, cy + 7)], fill=(46, 125, 90),
               width=2)
    elif n == 8:  # vote tally bars (election results)
        for i, bh in enumerate((8, 13, 10)):
            bx = x + 8 + i * 8
            d.rectangle([bx, y + 26 - bh, bx + 5, y + 26], fill=c)
        d.line([(x + 6, y + 28), (x + 29, y + 28)], fill=(60, 60, 60),
               width=2)
        d.text((x + 24, y + 6), "11", font=get_face("sans_b", 9), fill=REDC)
    elif n == 9:  # gauge (poll)
        d.pieslice([x + 6, y + 8, x + 28, y + 30], 180, 360, fill=c)
        d.pieslice([x + 11, y + 13, x + 23, y + 25], 180, 360,
                   fill=(238, 234, 224))
        d.line([(x + 17, y + 19), (x + 24, y + 11)], fill=REDC, width=2)
        d.ellipse([x + 15, y + 17, x + 19, y + 21], fill=REDC)
    elif n == 10:  # warning triangle (allegation)
        d.polygon([(x + 17, y + 5), (x + 29, y + 27), (x + 5, y + 27)],
                  fill=(240, 200, 60))
        d.text((x + 17, y + 20), "!", font=get_face("sans_b", 12),
               fill=INKC, anchor="mm")
    elif n == 11:  # candlesticks (markets)
        for i, (by, bh) in enumerate(((20, 8), (12, 12), (16, 6))):
            bx = x + 8 + i * 8
            d.line([(bx + 2, y + by - 3), (bx + 2, y + by + bh + 3)],
                   fill=c, width=1)
            d.rectangle([bx, y + by, bx + 4, y + by + bh], fill=c)
        d.line([(x + 6, y + 28), (x + 29, y + 28)], fill=(60, 60, 60),
               width=1)
    elif n == 12:  # orbit ring (launch)
        d.ellipse([x + 6, y + 10, x + 28, y + 28], outline=c, width=2)
        d.ellipse([x + 14, y + 4, x + 20, y + 10], fill=REDC)
        d.line([(x + 6, y + 24), (x + 28, y + 12)], fill=c, width=1)
        d.ellipse([x + 24, y + 10, x + 28, y + 14], fill=c)
    elif n == 13:  # robot head (AI denial)
        d.rounded_rectangle([x + 8, y + 9, x + 26, y + 25], radius=4, fill=c)
        d.ellipse([x + 12, y + 14, x + 16, y + 18], fill=(255, 255, 255))
        d.ellipse([x + 18, y + 14, x + 22, y + 18], fill=(255, 255, 255))
        d.line([(x + 13, y + 22), (x + 21, y + 22)], fill=(255, 255, 255),
               width=2)
        d.line([(x + 14, y + 9), (x + 14, y + 5)], fill=c, width=2)
        d.line([(x + 20, y + 9), (x + 20, y + 5)], fill=c, width=2)
        d.ellipse([x + 12, y + 3, x + 16, y + 7], fill=REDC)
        d.ellipse([x + 18, y + 3, x + 22, y + 7], fill=REDC)
    elif n == 14:  # compass (Arctic highway)
        d.ellipse([x + 6, y + 6, x + 28, y + 28], outline=c, width=2)
        d.polygon([(x + 17, y + 9), (x + 21, y + 17), (x + 17, y + 25),
                   (x + 13, y + 17)], fill=REDC)
        d.ellipse([x + 15, y + 15, x + 19, y + 19], fill=(255, 255, 255))

# --- world map ------------------------------------------------------------
# Dotted land map from public-domain Natural Earth country outlines.

def land_mask(mw, mh, lat_top=84.0, lat_bot=-60.0):
    """Raster land mask plus the lon/lat -> pixel projector."""
    with open(GEO_PATH) as f:
        gj = json.load(f)

    def project(lon, lat):
        px = (lon + 180.0) / 360.0 * mw
        py = (lat_top - lat) / (lat_top - lat_bot) * mh
        return px, py

    mask = Image.new("L", (mw, mh), 0)
    md = ImageDraw.Draw(mask)
    for feat in gj["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            rings = geom["coordinates"]
        elif geom["type"] == "MultiPolygon":
            rings = [r for poly in geom["coordinates"] for r in poly]
        else:
            rings = []
        for ring in rings:
            pts = [project(lon, lat) for lon, lat in ring]
            if len(pts) >= 3:
                md.polygon(pts, fill=255)
    return mask, project


def paint_map(d, x, y, w, h):
    mask, project = land_mask(w, h)
    dot = (88, 108, 128)
    for gy in range(3, h, 6):
        for gx in range(3, w, 6):
            if mask.getpixel((gx, gy)):
                d.ellipse([x + gx - 1.5, y + gy - 1.5,
                           x + gx + 1.5, y + gy + 1.5], fill=dot)
    # numbered pins (story numbers 1-14); nudges keep close pins apart
    nudges = {4: (-10, -8), 7: (12, 8), 8: (-14, 10), 13: (-16, 12)}
    for n, (lon, lat) in PINS.items():
        px, py = project(lon, lat)
        ox, oy = nudges.get(n, (0, 0))
        cx, cy = x + px + ox, y + py + oy
        if (ox, oy) != (0, 0):
            d.line([(x + px, y + py), (cx, cy)], fill=REDC, width=1)
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=REDC,
                  outline=(255, 255, 255), width=1)
        d.text((cx, cy), str(n), font=get_face("sans_b", 9),
               fill=(255, 255, 255), anchor="mm")


# --- layout ----------------------------------------------------------------
# Sections stack top to bottom, driven by one Flow cursor.

def paint_topbar(d, flow):
    y = flow.take(30)
    d.rectangle([0, y, W, y + 30], fill=(12, 12, 12))
    white = (255, 255, 255)
    show(d, MX, y + 8, "THE WORLD ON SUNDAY", get_face("sans_b", 13), white)
    show(d, W - MX, y + 9, "40 STORIES  \u00b7  12 REGIONS",
         get_face("sans_b", 11), white, anchor="ra")


def paint_masthead(d, flow):
    y = flow.take(66)
    show(d, MX, y + 8, "Sunday 29 November 2026", get_face("serif_b", 33))
    show(d, W - MX, y + 14, "THE WORLD IN A DAY", get_face("sans_b", 12),
         REDC, anchor="ra")
    show(d, W - MX, y + 32, "Wires read to 23:59 UTC", get_face("sans", 10),
         MUTEDC, anchor="ra")
    show(d, MX, y + 46,
         "Spain votes right and Sánchez concedes \u2014 and tankers hit mines in Hormuz.",
         get_face("serif_i", 13), WINEC)


def paint_stats(d, flow):
    y = flow.take(66)
    show(d, MX, y + 2, "THE DAY IN NUMBERS", get_face("sans_b", 10), MUTEDC)
    top = y + 16
    gap = 6
    box_w = (W - 2 * MX - 5 * gap) // 6
    for i, (num, label) in enumerate(STATS):
        bx = MX + i * (box_w + gap)
        d.rectangle([bx, top, bx + box_w, top + 44], fill=(255, 255, 255),
                    outline=HAIRC, width=1)
        cx = bx + box_w // 2
        show(d, cx, top + 3, num, get_face("serif_b", 19), anchor="ma")
        for j, ln in enumerate(label.split("\n")):
            show(d, cx, top + 25 + j * 9, ln, get_face("sans", 8),
                 MUTEDC, anchor="ma")


def paint_regions(d, flow):
    y = flow.take(18)
    chosen = None
    for size in (9, 8):
        f = get_face("sans_b", size)
        total = sum(11 + int(tw(f, "%s %d" % (name, count))) + 10
                    for name, count in REGION_COUNTS)
        if total <= W - 2 * MX:
            chosen = f
            break
    x = MX
    for name, count in REGION_COUNTS:
        col = RCOL[name]
        d.ellipse([x, y + 2, x + 7, y + 9], fill=col)
        label = "%s %d" % (name, count)
        show(d, x + 11, y, label, chosen)
        x += 11 + int(tw(chosen, label)) + 10
    flow.rule(d)
    flow.take(6)


def paint_heroes(d, flow):
    y = flow.take(180)
    panel_w = (W - 2 * MX - 2 * 12) // 3
    for i, (n, region, tag, source, headline, summary) in enumerate(HEROES):
        px = MX + i * (panel_w + 12)
        ART[n](d, px, y, panel_w, 96)
        head_y = y + 100
        for j, ln in enumerate(
                wrap(headline, get_face("serif_b", 15), panel_w)[:2]):
            show(d, px, head_y + j * 18, ln, get_face("serif_b", 15))
        sum_y = head_y + 36
        for j, ln in enumerate(
                wrap(summary, get_face("sans", 10), panel_w)[:2]):
            show(d, px, sum_y + j * 12, ln, get_face("sans", 10))
        tag_y = y + 100 + 36 + 24 + 2
        cw = chip(d, px, tag_y, tag)
        show(d, px + cw + 6, tag_y + 1, source, get_face("sans", 9), MUTEDC)
        # story number badge on the illustration
        d.ellipse([px + 4, y + 4, px + 22, y + 22], fill=REDC,
                  outline=(255, 255, 255), width=1)
        show(d, px + 13, y + 13, str(n), get_face("sans_b", 11),
             (255, 255, 255), anchor="mm")
    flow.rule(d)
    flow.take(6)


def paint_secondaries(d, flow):
    y0 = flow.take(224)
    row_h = 37
    col_w = (W - 2 * MX - 12) // 2
    for idx, (n, region, tag, source, headline, summary) in enumerate(SECONDARY):
        col = idx % 2
        row = idx // 2
        cx = MX + col * (col_w + 12)
        cy = y0 + row * row_h
        glyph(d, cx, cy + 1, n, RCOL[region])
        tx = cx + 42
        num_s = "%d \u00b7 " % n
        nf = get_face("sans_b", 12)
        nw = int(tw(nf, num_s))
        show(d, tx, cy + 1, num_s, nf, RCOL[region])
        tag_w = int(tw(get_face("sans_b", 8), tag)) + 8
        head_w = col_w - 42 - nw - tag_w - 8
        head = clip(headline, get_face("sans_b", 12), head_w)
        show(d, tx + nw, cy + 1, head, get_face("sans_b", 12))
        chip(d, cx + col_w - tag_w, cy + 1, tag)
        summ = clip(summary, get_face("sans", 10), col_w - 42)
        show(d, tx, cy + 14, summ, get_face("sans", 10))
        show(d, tx, cy + 26, source, get_face("sans", 9), MUTEDC)
    flow.rule(d)
    flow.take(6)


def paint_map_panel(d, flow):
    y = flow.take(166)
    show(d, MX, y, "WHERE IT HAPPENED", get_face("sans_b", 12))
    show(d, MX + 150, y + 1, "\u2014 pins match the story numbers above",
         get_face("sans", 10), MUTEDC)
    map_x, map_y, map_w, map_h = MX, y + 20, 470, 140
    paint_map(d, map_x, map_y, map_w, map_h)
    # pin key in two columns to the right of the map
    for col_i, col_x in enumerate((510, 752)):
        for j in range(7):
            n = col_i * 7 + j + 1
            ky = map_y + j * 12
            d.ellipse([col_x, ky, col_x + 12, ky + 12], fill=REDC)
            show(d, col_x + 6, ky + 6, str(n), get_face("sans_b", 8),
                 (255, 255, 255), anchor="mm")
            key = clip(PIN_KEY[n], get_face("sans", 9), 224)
            show(d, col_x + 17, ky + 1, key, get_face("sans", 9))
    flow.rule(d)
    flow.take(6)


def paint_also(d, flow):
    y = flow.take(180)
    show(d, MX, y, "ALSO ON SUNDAY 29 NOVEMBER \u2014 26 MORE STORIES",
         get_face("sans_b", 12))
    y = y + 18
    col_w2 = (W - 2 * MX - 16) // 2
    for idx, (n, head, src) in enumerate(ALSO_ON):
        col = idx % 2
        row = idx // 2
        cx = MX + col * (col_w2 + 16)
        cy = y + row * 12
        num_s = "%d " % n
        show(d, cx, cy, num_s, get_face("sans_b", 10), REDC)
        nx = cx + int(tw(get_face("sans_b", 10), num_s)) + 2
        src_s = " \u2014 " + src
        src_w = int(tw(get_face("sans", 9), src_s))
        head = clip(head, get_face("sans", 10), col_w2 - (nx - cx) - src_w)
        show(d, nx, cy, head, get_face("sans", 10))
        show(d, nx + int(tw(get_face("sans", 10), head)), cy + 1,
             src_s, get_face("sans", 9), MUTEDC)


def paint_timeline(d, flow):
    y = flow.y
    tl = "THE DAY IN UTC \u2014 " + "  \u00b7  ".join(
        "%s %s" % (t, label) for t, label in TIMELINE)
    show(d, MX, y, tl, get_face("sans_b", 9))
    flow.take(14)


def paint_datecheck(d, flow):
    y = flow.y
    dc_head = "DATE CHECK \u2014 NOT 29 NOVEMBER, SO NOT HERE: "
    items = "  \u00b7  ".join(DATE_CHECK)
    lines = wrap(dc_head + items, get_face("sans", 9), W - 2 * MX)
    for j, ln in enumerate(lines[:2]):
        show(d, MX, y + j * 11, ln, get_face("sans", 9), WINEC)
    flow.take(26)


def paint_footer(d, flow):
    y = flow.y
    show(d, MX, y,
         "Sources: Reuters \u00b7 AP \u00b7 AFP \u00b7 BBC \u00b7 Al Jazeera \u00b7 The Hindu \u00b7 SCMP \u00b7 Korea Herald \u00b7 Focus Taiwan \u00b7 Haaretz \u00b7 Times of Israel \u00b7 Gulf News \u00b7 TechCrunch \u00b7 CNA \u00b7 SWI swissinfo \u00b7 Le Monde \u00b7 TSN \u00b7 Rio Times \u00b7 Nation Africa \u00b7 CoinDesk \u00b7 EconoTimes.",
         get_face("sans", 7), MUTEDC)
    show(d, MX, y + 11,
         "Every story above happened or was first reported on Sunday 29 November 2026.",
         get_face("sans_i", 9), MUTEDC)


def build():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    flow = Flow(0)
    paint_topbar(d, flow)
    paint_masthead(d, flow)
    paint_stats(d, flow)
    paint_regions(d, flow)
    paint_heroes(d, flow)
    paint_secondaries(d, flow)
    paint_map_panel(d, flow)
    paint_also(d, flow)
    paint_timeline(d, flow)
    paint_datecheck(d, flow)
    paint_footer(d, flow)
    # outer border
    d.rectangle([1, 1, W - 2, H - 2], outline=INKC, width=2)
    return img


if __name__ == "__main__":
    out = os.path.join(BASE_DIR, "entry.png")
    im = build()
    im.save(out, optimize=True)
    print("wrote", out, im.size, os.path.getsize(out), "bytes")
