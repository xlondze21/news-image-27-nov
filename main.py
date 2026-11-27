#!/usr/bin/env python3
"""News image 27 Nov 2026 — draws one 1024x1024 PNG summing up Friday 27 Nov 2026.

Stdlib + Pillow only, no network, fully deterministic: same input, same bytes.
Renders straight to $MAKEFUN_OUTPUT_DIR/entry.png; if Pillow cannot be
imported it copies the pre-rendered entry.png shipped beside this file.
"""
import os
import shutil
import sys

W, H = 1024, 1024
M = 16                      # side margin
CW = W - 2 * M              # content width = 992

# --- palette: newsprint -------------------------------------------------
PAPER = (247, 242, 232)
INK = (20, 20, 20)
RED = (178, 34, 24)
NAVY = (27, 42, 74)
TEAL = (14, 110, 110)
GOLD = (198, 142, 22)
GREY = (110, 108, 100)
LINE = (200, 192, 175)
CARD = (255, 255, 255)
SKY = (214, 230, 238)
SAND = (238, 224, 196)
GREEN = (31, 122, 63)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SERIF = os.path.join(FONT_DIR, "DejaVuSerif.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def _font(path, size):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def wrap(draw, text, font, max_w):
    """Greedy word wrap by pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, x, y, lines, font, fill=INK, leading=None):
    """Draw lines top-left; returns y after the last line."""
    if leading is None:
        leading = font.size + 3
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def badge(draw, x, y, label, fill):
    """Small status badge; returns its width."""
    f = _font(SANS_B, 11)
    w = int(draw.textlength(label, font=f)) + 12
    draw.rounded_rectangle([x, y, x + w, y + 16], radius=3, fill=fill)
    draw.text((x + 6, y + 2), label, font=f, fill=(255, 255, 255))
    return w


def chip(draw, x, y, label, count):
    f1 = _font(SANS_B, 12)
    f2 = _font(SANS, 12)
    w = int(draw.textlength(label + " " + str(count), font=f1)) + 18
    draw.rounded_rectangle([x, y, x + w, y + 24], radius=12, fill=NAVY)
    draw.text((x + 9, y + 5), label, font=f1, fill=(255, 255, 255))
    draw.text((x + 9 + int(draw.textlength(label + " ", font=f1)), y + 5),
              str(count), font=f2, fill=(255, 214, 90))
    return w


# --- story data: every item happened / was first reported Fri 27 Nov 2026 --
BIG = [
    dict(n=1, region="ASIA", status="CONFIRMED", scene="chart",
         big="+15%", head="China stocks soar most in two years",
         detail="Shanghai +3.7%, CSI300 +4.2% at Friday's close; STAR 50 "
                "jumps 15%, chips 19%, as Beijing orders state investors "
                "to steady the market.",
         src="Reuters", lon=116.4, lat=39.9),
    dict(n=2, region="EUROPE", status="CONFIRMED", scene="summit",
         big="€45bn", head="EU summit ends with no deal",
         detail="After 12+ hours in Brussels, leaders fail to agree the "
                "2028-2034 budget (€1.58tn) or a €45bn Ukraine loan for "
                "2027. They retry on 17-18 Dec.",
         src="AP", lon=4.35, lat=50.85),
    dict(n=3, region="OCEANIA", status="CONFIRMED", scene="ballot",
         big="65/130", head="New Zealand hung parliament",
         detail="Final results: Luxon's coalition wins 65 of 130 seats, one "
                "short. Newcomer Opportunity (7 seats) is kingmaker; "
                "Luxon opens talks with its leader.",
         src="Reuters", lon=174.8, lat=-41.3),
]

SMALL = [
    dict(n=4, region="MIDDLE EAST", status="CONFIRMED", scene="oil",
         big="$97", head="Brent nears $97 on Gulf attacks",
         detail="Brent $97.30, best since 9 Nov",
         src="Reuters", lon=56.0, lat=26.0),
    dict(n=5, region="AFRICA", status="OFFICIAL", scene="wheat",
         big="16", head="Hunger to worsen in 16 hotspots",
         detail="El Nino adds Africa, C. America",
         src="FAO/WFP", lon=32.5, lat=15.5),
    dict(n=6, region="EUROPE", status="OFFICIAL", scene="hack",
         big="01:30", head="AFP hit by cyberattack",
         detail="Forum offline; attacker unknown",
         src="AFP", lon=2.35, lat=48.85),
    dict(n=7, region="EUROPE", status="CONFIRMED", scene="spain",
         big="SUN", head="Spain wraps up election campaign",
         detail="Sanchez defies polls; vote Sun",
         src="Reuters", lon=-3.7, lat=40.4),
    dict(n=8, region="N. AMERICA", status="REPORTED", scene="bag",
         big="$12.9bn", head="Black Friday: $12.9bn online",
         detail="Adobe forecast; US shut at 1 PM",
         src="Adobe", lon=-74.0, lat=40.7),
    dict(n=9, region="N. AMERICA", status="CONFIRMED", scene="storm",
         big="961k", head="Storm leaves 961,000 in the dark",
         detail="445 flights axed; parade to Sat",
         src="PowerOutage.us", lon=-77.0, lat=38.9),
    dict(n=10, region="ASIA", status="OFFICIAL", scene="court",
         big="3", head="Duterte trial opens Monday",
         detail="3 counts over the drug war",
         src="ICC", lon=4.3, lat=52.08),
    dict(n=11, region="EUROPE", status="REPORTED", scene="ball",
         big="2", head="FIFA hacked as well",
         detail="Unauthorised access to its data",
         src="AFP", lon=8.5, lat=47.37),
]

ALSO = [
    (12, "IRAN DENIES ROLE - Blames Zelensky 'false flag' (Fox)"),
    (13, "HORMUZ MINES - IRGC: 2 tankers hit mines (Reuters)"),
    (14, "TRUMP - Putin may join G20; 'pull back', he urges (AP)"),
    (15, "N. KOREA - Missile and shell aid to Russia pauses (Fox)"),
    (16, "UKRAINE STRIKES - Drones hit Tula plants (OSNT)"),
    (17, "CRIMEA BLACKOUT - Sevastopol, Simferopol out (Fox)"),
    (18, "FINLAND - Border security law extended to 2028 (Feed)"),
    (19, "POLAND - Defence agency signs Palantir deal (Feed)"),
    (20, "SERBIA - Presidential vote set for 27 December (Feed)"),
    (21, "UK BOMB THREAT - Police probe HMS Excellent (Feed)"),
    (22, "DEPARDIEU TO TRIAL - Trial ordered, 2018 case (Feed)"),
    (23, "GAZA - 38,000+ women killed, group says (Feed)"),
    (24, "WEST BANK - Israel detains 11, ex-lawmaker (Feed)"),
    (25, "MYANMAR - Rejects parts of ICJ genocide ruling (Feed)"),
    (26, "DR CONGO - Ebola cases pass 12,000 infections (Feed)"),
    (27, "KENYA - Court blocks US-backed Ebola facility (Feed)"),
    (28, "EGYPT - Buys 100 FA-50 jets, 70 built at home (Feed)"),
    (29, "INDONESIA - Mine flood toll 13 dead, 13 missing (Feed)"),
    (30, "EGYPT UPDATE - Driver held after Cairo fire (Feed)"),
    (31, "BANGKOK - Refinery blast hurts at least 9 (Feed)"),
    (32, "DRONE RECORD - 727 km/h flight in Germany (Feed)"),
    (33, "INDIA - Modi to revive women's quota bill (Feed)"),
    (34, "BANGLADESH - Ex-aide to Hasina arrested (Feed)"),
    (35, "OPEC+ SUNDAY - May hold output steady (Reuters)"),
]

TIMELINE = [
    ("00:30", "AFP hack begins"),
    ("04:00", "NZ final results"),
    ("07:00", "FAO/WFP hunger report"),
    ("09:35", "Brent $97.30, month high"),
    ("13:30", "US markets open, short day"),
    ("18:00", "US markets close early"),
]

REGIONS = [("EUROPE", 13), ("MIDDLE EAST", 6), ("ASIA", 5), ("AFRICA", 5),
           ("N. AMERICA", 3), ("S. ASIA", 2), ("OCEANIA", 1)]


# --- vector scenes (all drawn in code, no photos) -------------------------
def scene_chart(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 244, 232))
    base = y + h - 12
    bars = [0.25, 0.4, 0.35, 0.6, 0.55, 0.8, 0.95]
    bw = w // 9
    for i, f in enumerate(bars):
        bx = x + 6 + i * bw
        bh = int((h - 24) * f)
        d.rectangle([bx, base - bh, bx + bw - 3, base], fill=GREEN)
    d.line([(x + 4, base - int((h - 24) * 0.2)), (x + w - 6, base - int((h - 24) * 0.95))],
           fill=RED, width=4)
    d.polygon([(x + w - 16, base - int((h - 24) * 0.95) - 2),
               (x + w - 4, base - int((h - 24) * 0.95) - 2),
               (x + w - 10, base - int((h - 24) * 0.95) + 10)], fill=RED)


def scene_summit(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 228, 240))
    d.ellipse([x + w * 0.18, y + h * 0.30, x + w * 0.82, y + h * 0.78],
              fill=(120, 130, 160))
    d.ellipse([x + w * 0.30, y + h * 0.40, x + w * 0.70, y + h * 0.68],
              fill=(240, 240, 235))
    for i in range(7):
        ang = 3.14159 * (0.15 + 0.7 * i / 6.0)
        import math
        cx = x + w * 0.5 + math.cos(ang) * w * 0.36
        cy = y + h * 0.55 - math.sin(ang) * h * 0.22
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=NAVY)
    f = _font(SANS_B, 22)
    d.text((x + w * 0.5 - 12, y + h * 0.42), "EU", font=f, fill=NAVY)


def scene_ballot(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 226, 214))
    d.rectangle([x + w * 0.18, y + h * 0.40, x + w * 0.82, y + h * 0.85],
                fill=(70, 82, 120))
    d.rectangle([x + w * 0.12, y + h * 0.30, x + w * 0.88, y + h * 0.42],
                fill=(50, 60, 95))
    d.rectangle([x + w * 0.46, y + h * 0.33, x + w * 0.54, y + h * 0.38],
                fill=PAPER)
    d.polygon([(x + w * 0.36, y + h * 0.10), (x + w * 0.58, y + h * 0.06),
               (x + w * 0.64, y + h * 0.30), (x + w * 0.42, y + h * 0.34)],
              fill=(255, 255, 255), outline=INK)
    d.line([(x + w * 0.44, y + h * 0.20), (x + w * 0.49, y + h * 0.26),
            (x + w * 0.58, y + h * 0.13)], fill=GREEN, width=3)
    d.rectangle([x + w * 0.30, y + h * 0.55, x + w * 0.70, y + h * 0.72],
                fill=(255, 255, 255))
    f = _font(SANS_B, 13)
    d.text((x + w * 0.40, y + h * 0.58), "VOTE", font=f, fill=NAVY)


def scene_oil(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 204))
    d.polygon([(x + w * 0.15, y + h * 0.85), (x + w * 0.45, y + h * 0.15),
               (x + w * 0.55, y + h * 0.15), (x + w * 0.85, y + h * 0.85)],
              fill=(60, 60, 60))
    d.polygon([(x + w * 0.42, y + h * 0.10), (x + w * 0.58, y + h * 0.10),
               (x + w * 0.52, y + h * 0.30), (x + w * 0.48, y + h * 0.30)],
              fill=(60, 60, 60))
    d.ellipse([x + w * 0.60, y + h * 0.10, x + w * 0.72, y + h * 0.26],
              fill=GOLD)
    d.rectangle([x + w * 0.10, y + h * 0.85, x + w * 0.90, y + h * 0.90],
                fill=(120, 90, 50))


def scene_wheat(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 232, 200))
    for k in range(3):
        cx = x + w * (0.28 + 0.22 * k)
        d.line([(cx, y + h * 0.88), (cx, y + h * 0.25)], fill=(150, 110, 40),
               width=3)
        for j in range(4):
            gy = y + h * (0.28 + 0.14 * j)
            d.ellipse([cx - 7, gy - 5, cx + 7, gy + 5], fill=GOLD)
    d.ellipse([x + w * 0.68, y + h * 0.12, x + w * 0.92, y + h * 0.36],
              fill=(230, 120, 60))


def scene_hack(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(224, 228, 236))
    d.rectangle([x + w * 0.18, y + h * 0.18, x + w * 0.82, y + h * 0.72],
                fill=NAVY)
    d.rectangle([x + w * 0.30, y + h * 0.72, x + w * 0.70, y + h * 0.80],
                fill=NAVY)
    f = _font(SANS_B, 30)
    d.text((x + w * 0.44, y + h * 0.28), "!", font=f, fill=(255, 214, 90))
    d.line([(x + w * 0.28, y + h * 0.60), (x + w * 0.72, y + h * 0.60)],
           fill=(255, 255, 255), width=3)


def scene_spain(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 238, 228))
    d.rectangle([x + w * 0.12, y + h * 0.25, x + w * 0.88, y + h * 0.75],
                fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([x + w * 0.12, y + h * 0.25, x + w * 0.88, y + h * 0.38],
                fill=RED)
    d.rectangle([x + w * 0.12, y + h * 0.62, x + w * 0.88, y + h * 0.75],
                fill=RED)
    d.rectangle([x + w * 0.12, y + h * 0.38, x + w * 0.88, y + h * 0.62],
                fill=(255, 200, 40))
    f = _font(SANS_B, 13)
    vt = "VOTA"
    d.text((x + (w - d.textlength(vt, font=f)) / 2, y + h * 0.42), vt,
           font=f, fill=RED)


def scene_bag(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(236, 224, 238))
    d.polygon([(x + w * 0.25, y + h * 0.30), (x + w * 0.75, y + h * 0.30),
               (x + w * 0.68, y + h * 0.85), (x + w * 0.32, y + h * 0.85)],
              fill=RED)
    d.arc([x + w * 0.38, y + h * 0.08, x + w * 0.62, y + h * 0.38],
          start=180, end=360, fill=INK, width=4)
    f = _font(SANS_B, 18)
    d.text((x + w * 0.38, y + h * 0.48), "%", font=f, fill=(255, 255, 255))


def scene_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 220, 230))
    d.ellipse([x + w * 0.15, y + h * 0.18, x + w * 0.55, y + h * 0.48],
              fill=(90, 100, 115))
    d.ellipse([x + w * 0.45, y + h * 0.10, x + w * 0.85, y + h * 0.42],
              fill=(70, 80, 95))
    d.polygon([(x + w * 0.52, y + h * 0.45), (x + w * 0.38, y + h * 0.70),
               (x + w * 0.50, y + h * 0.70), (x + w * 0.40, y + h * 0.90),
               (x + w * 0.62, y + h * 0.58), (x + w * 0.50, y + h * 0.58)],
              fill=(255, 200, 40))
    for k in range(3):
        rx = x + w * (0.25 + 0.2 * k)
        d.line([(rx, y + h * 0.62), (rx - 4, y + h * 0.78)], fill=TEAL, width=3)


def scene_court(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 230, 236))
    d.polygon([(x + w * 0.12, y + h * 0.30), (x + w * 0.50, y + h * 0.08),
               (x + w * 0.88, y + h * 0.30)], fill=NAVY)
    for k in range(4):
        cx = x + w * (0.20 + 0.20 * k)
        d.rectangle([cx - 5, y + h * 0.34, cx + 5, y + h * 0.80],
                    fill=(240, 240, 235), outline=INK, width=1)
    d.rectangle([x + w * 0.12, y + h * 0.80, x + w * 0.88, y + h * 0.88],
                fill=NAVY)


def scene_ball(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 238, 222))
    cx, cy, r = x + w * 0.5, y + h * 0.5, min(w, h) * 0.36
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255),
              outline=INK, width=2)
    import math
    pts = []
    for i in range(5):
        a = -math.pi / 2 + i * 2 * math.pi / 5
        pts.append((cx + r * 0.45 * math.cos(a), cy + r * 0.45 * math.sin(a)))
    d.polygon(pts, fill=INK)
    for px, py in pts:
        d.line([(cx, cy), (px, py)], fill=INK, width=2)


SCENES = {"chart": scene_chart, "summit": scene_summit, "ballot": scene_ballot,
          "oil": scene_oil, "wheat": scene_wheat, "hack": scene_hack,
          "spain": scene_spain, "bag": scene_bag, "storm": scene_storm,
          "court": scene_court, "ball": scene_ball}


def number_badge(d, x, y, n):
    f = _font(SANS_B, 15)
    d.ellipse([x, y, x + 26, y + 26], fill=RED)
    t = str(n)
    tw = d.textlength(t, font=f)
    d.text((x + (26 - tw) / 2, y + 4), t, font=f, fill=(255, 255, 255))


# --- simplified world map (schematic continents, equirectangular) --------
CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-75, 62),
     (-65, 60), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-80, 26),
     (-85, 20), (-90, 15), (-97, 16), (-105, 20), (-110, 24), (-117, 33),
     (-125, 40), (-125, 49), (-135, 58), (-155, 58), (-165, 60)],
    [(-45, 60), (-30, 68), (-22, 70), (-25, 76), (-40, 80), (-55, 76),
     (-58, 64)],
    [(-80, 10), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-40, -5),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -52),
     (-73, -50), (-73, -37), (-70, -20), (-80, -5)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -18), (32, -26),
     (20, -35), (15, -30), (12, -18), (9, 4), (-8, 5), (-13, 8)],
    [(-10, 36), (-9, 43), (-2, 48), (-5, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (25, 65),
     (20, 70), (15, 70), (5, 62), (5, 58), (-2, 55), (-5, 50), (-10, 43),
     (-10, 37), (0, 38), (10, 38), (18, 40), (23, 40), (28, 41), (30, 36),
     (22, 37), (15, 38), (8, 39), (3, 42), (-2, 37)],
    [(30, 36), (35, 36), (40, 38), (48, 39), (55, 40), (60, 42), (65, 45),
     (70, 50), (75, 55), (80, 60), (85, 65), (90, 70), (100, 72), (110, 74),
     (120, 73), (130, 72), (140, 72), (150, 70), (160, 66), (170, 66),
     (178, 65), (170, 60), (162, 58), (158, 52), (150, 45), (142, 40),
     (135, 35), (130, 32), (127, 35), (122, 38), (120, 32), (115, 25),
     (110, 20), (108, 12), (105, 8), (100, 8), (98, 12), (95, 16),
     (92, 20), (88, 22), (85, 19), (80, 15), (77, 8), (75, 12), (72, 20),
     (68, 23), (62, 25), (58, 26), (55, 26), (52, 26), (50, 29), (48, 30),
     (44, 29), (40, 32), (36, 36)],
    [(113, -22), (114, -30), (115, -35), (124, -33), (130, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -32), (153, -27), (150, -22),
     (146, -19), (142, -15), (142, -11), (137, -12), (135, -15), (132, -12),
     (130, -13), (126, -14), (122, -17), (118, -20)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (125, -9), (130, -4), (135, -2), (140, -4), (138, -8), (130, -8),
     (120, -6), (110, -4), (100, 2)],
    [(130, 31), (133, 34), (137, 35), (140, 38), (142, 42), (145, 44),
     (142, 42), (140, 38), (136, 35), (132, 33)],
]


def draw_map(d, mx, my, mw, mh):
    d.rectangle([mx, my, mx + mw, my + mh], fill=(196, 216, 228),
                outline=INK, width=1)
    for poly in CONTINENTS:
        pts = [(mx + (lon + 180) / 360.0 * mw,
                my + (90 - lat) / 180.0 * mh) for lon, lat in poly]
        d.polygon(pts, fill=(222, 200, 150), outline=(120, 100, 60))
    for s in BIG + SMALL:
        px = mx + (s["lon"] + 180) / 360.0 * mw
        py = my + (90 - s["lat"]) / 180.0 * mh
        r = 9
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=2)
        f = _font(SANS_B, 10)
        t = str(s["n"])
        tw = d.textlength(t, font=f)
        d.text((px - tw / 2, py - 6), t, font=f, fill=(255, 255, 255))


# --- page -----------------------------------------------------------------
def render():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    y = 12

    # masthead
    d.line([(M, y + 2), (W - M, y + 2)], fill=INK, width=3)
    f_mast = _font(SERIF_B, 40)
    t = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(t, font=f_mast)) / 2, y + 8), t, font=f_mast,
           fill=INK)
    y += 52
    f_date = _font(SERIF_B, 27)
    t = "FRIDAY 27 NOVEMBER 2026"
    d.text(((W - d.textlength(t, font=f_date)) / 2, y), t, font=f_date,
           fill=RED)
    y += 38
    d.line([(M, y), (W - M, y)], fill=INK, width=2)
    d.line([(M, y + 4), (W - M, y + 4)], fill=INK, width=1)
    y += 10

    # subhead: top of the day
    f_lab = _font(SANS_B, 11)
    d.text((M, y), "TOP OF THE DAY", font=f_lab, fill=RED)
    y += 15
    f_sub = _font(SANS, 14)
    subs = [
        "1  China stocks soar most in two years as Beijing backs the market",
        "2  EU summit ends with no deal on the budget or the €45bn Ukraine loan",
        "3  New Zealand hung parliament: Luxon 65 of 130, one seat short",
    ]
    for s in subs:
        d.text((M, y), s, font=f_sub, fill=INK)
        y += 18
    y += 4

    # region chips
    cx = M
    for label, count in REGIONS:
        cx += chip(d, cx, y, label, count) + 7
    y += 30

    # timeline strip
    d.rectangle([M, y, W - M, y + 46], fill=NAVY)
    f_tl = _font(SANS_B, 12)
    f_tx = _font(SANS, 11)
    slot = CW / len(TIMELINE)
    for i, (tm, ev) in enumerate(TIMELINE):
        sx = M + i * slot + 8
        d.text((sx, y + 6), tm, font=f_tl, fill=(255, 214, 90))
        y2 = y + 24
        for ln in wrap(d, ev, f_tx, slot - 16):
            d.text((sx, y2), ln, font=f_tx, fill=(255, 255, 255))
            y2 += 13
        if i:
            d.line([(M + i * slot, y + 6), (M + i * slot, y + 44)],
                   fill=(90, 105, 140), width=1)
    y += 58

    # 3 big cards
    gap = 8
    bw = (CW - 2 * gap) // 3
    bh = 208
    f_big = _font(SANS_B, 17)
    f_det = _font(SANS, 12)
    for i, s in enumerate(BIG):
        bx = M + i * (bw + gap)
        d.rectangle([bx, y, bx + bw, y + bh], fill=CARD, outline=LINE, width=1)
        SCENES[s["scene"]](d, bx + 1, y + 1, bw - 2, 96)
        number_badge(d, bx + 8, y + 8, s["n"])
        badge(d, bx + bw - 92, y + 8, s["status"], RED if s["status"] == "CONFIRMED" else NAVY)
        f_num = _font(SANS_B, 26)
        bw_txt = d.textlength(s["big"], font=f_num)
        d.rectangle([bx + 6, y + 58, bx + 14 + bw_txt, y + 94], fill=PAPER)
        d.text((bx + 10, y + 62), s["big"], font=f_num, fill=RED)
        ty = y + 104
        for ln in wrap(d, s["head"], f_big, bw - 16):
            d.text((bx + 8, ty), ln, font=f_big, fill=INK)
            ty += 20
        ty += 2
        for ln in wrap(d, s["detail"], f_det, bw - 16)[:3]:
            d.text((bx + 8, ty), ln, font=f_det, fill=(60, 60, 60))
            ty += 15
        d.text((bx + 8, y + bh - 16), "Source: " + s["src"],
               font=_font(SANS, 10), fill=GREY)
    y += bh + 8

    # 8 small cards, 4 x 2
    sw = (CW - 3 * gap) // 4
    sh = 82
    f_sm = _font(SANS_B, 12)
    f_sd = _font(SANS, 10)
    for row in range(2):
        for col in range(4):
            s = SMALL[row * 4 + col]
            sx = M + col * (sw + gap)
            sy = y + row * (sh + gap)
            d.rectangle([sx, sy, sx + sw, sy + sh], fill=CARD,
                        outline=LINE, width=1)
            SCENES[s["scene"]](d, sx + 1, sy + 1, 64, sh - 2)
            number_badge(d, sx + 4, sy + 4, s["n"])
            f_bn = _font(SANS_B, 15)
            d.text((sx + 70, sy + 5), s["big"], font=f_bn, fill=RED)
            ty = sy + 24
            for ln in wrap(d, s["head"], f_sm, sw - 74)[:2]:
                d.text((sx + 70, ty), ln, font=f_sm, fill=INK)
                ty += 14
            for ln in wrap(d, s["detail"], f_sd, sw - 74)[:1]:
                d.text((sx + 70, ty), ln, font=f_sd, fill=(60, 60, 60))
                ty += 12
            d.text((sx + 70, ty), s["src"], font=_font(SANS, 9), fill=GREY)
    y += 2 * sh + gap + 8

    # middle: ALSO list (left) + map (right)
    mid_top = y
    f_sec = _font(SANS_B, 13)
    d.text((M, y), "ALSO ON FRIDAY 27 NOVEMBER  -  24 MORE STORIES",
           font=f_sec, fill=INK)
    d.text((M + 640, y), "WHERE IT HAPPENED", font=f_sec, fill=INK)
    y += 20
    f_al = _font(SANS, 11)
    col_w = 306
    for idx, (n, text) in enumerate(ALSO):
        col = idx // 12
        row = idx % 12
        ax = M + col * (col_w + 8)
        ay = y + row * 18
        d.text((ax, ay), text, font=f_al, fill=INK)
    draw_map(d, M + 640, y, CW - 640, 178)
    f_cap = _font(SANS, 10)
    d.text((M + 640, y + 182),
           "Pins 1-11 match the numbered stories above.",
           font=f_cap, fill=GREY)
    d.text((M + 640, y + 196),
           "Regions: Europe 13 - Middle East 6 - Asia 5 -",
           font=f_cap, fill=GREY)
    d.text((M + 640, y + 210),
           "Africa 5 - N. America 3 - S. Asia 2 - Oceania 1",
           font=f_cap, fill=GREY)
    y = mid_top + 238

    # footer: date check + how sure
    d.rectangle([M, y, W - M, y + 104], fill=(255, 255, 255),
                outline=RED, width=2)
    f_fh = _font(SANS_B, 12)
    f_ft = _font(SANS, 11)
    d.text((M + 10, y + 8), "DATE CHECK", font=f_fh, fill=RED)
    d.text((M + 430, y + 8), "HOW SURE", font=f_fh, fill=RED)
    lines_l = [
        "Every story above happened or was first reported on",
        "Friday 27 November 2026, in some time zone.",
        "US markets: closed Thu 26 Nov (Thanksgiving); Fri",
        "27 Nov short session, closed 1 PM ET.",
        "LEFT OUT (other days): Kuwait strike + Jazan hit",
        "(Thu 26 Nov), Cairo fire (Wed 25), COP31 (22 Nov).",
    ]
    ty = y + 26
    for ln in lines_l:
        d.text((M + 10, ty), ln, font=f_ft, fill=INK)
        ty += 13
    lines_r = [
        "CONFIRMED - 2+ outlets agree",
        "OFFICIAL - on the record",
        "REPORTED - one outlet",
        "CLAIM - one side only",
        "Sources: Reuters, AP, AFP, Al Jazeera,",
        "FAO/WFP, ICC, Adobe, FlightAware.",
    ]
    ty = y + 26
    for ln in lines_r:
        d.text((M + 430, ty), ln, font=f_ft, fill=INK)
        ty += 13
    y += 104
    if y > H - 8:
        raise SystemExit("layout overflow: y=%d" % y)
    return img


def main():
    try:
        from PIL import Image  # noqa: F401
    except Exception:
        here = os.path.dirname(os.path.abspath(__file__))
        outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
        os.makedirs(outdir, exist_ok=True)
        shutil.copy(os.path.join(here, "entry.png"),
                    os.path.join(outdir, "entry.png"))
        print("pillow missing: copied pre-rendered entry.png")
        return
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        os.makedirs(outdir, exist_ok=True)
        test = os.path.join(outdir, ".writetest")
        with open(test, "w") as fh:
            fh.write("ok")
        os.remove(test)
    except OSError:
        outdir = "output"
        os.makedirs(outdir, exist_ok=True)
    img = render()
    path = os.path.join(outdir, "entry.png")
    img.save(path, format="PNG", optimize=True)
    print("wrote %s %d bytes %s" % (path, os.path.getsize(path), img.size))


if __name__ == "__main__":
    main()
