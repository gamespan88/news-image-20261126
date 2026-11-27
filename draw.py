#!/usr/bin/env python3
"""THE WORLD IN ONE DAY — Thursday 26 November 2026.
Draws the one-page news summary into entry.png (1024x1024) with Pillow.
Every story was verified against wire reporting of Thursday 26 Nov 2026.
Scenes are drawn into their own tile images and pasted, so nothing bleeds.
"""
from PIL import Image, ImageDraw, ImageFont
import math, os

W = H = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

FD = "/usr/share/fonts/truetype/dejavu/"
def F(name, size):
    return ImageFont.truetype(FD + name, size)
SERIF_B = lambda s: F("DejaVuSerif-Bold.ttf", s)
SANS_B = lambda s: F("DejaVuSans-Bold.ttf", s)
SANS = lambda s: F("DejaVuSans.ttf", s)
SANS_O = lambda s: F("DejaVuSans-Oblique.ttf", s)

NAVY = (13, 27, 51)
PAPER = (247, 243, 233)
INK = (18, 20, 24)
RED = (178, 34, 44)
GREY = (96, 100, 108)
CHIP = {
    "OFFICIAL": (23, 94, 52),
    "CONFIRMED": (21, 78, 132),
    "REPORTED": (176, 108, 18),
    "CLAIM": (150, 40, 120),
}

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def text(d, xy, s, font, fill=INK, anchor="la"):
    d.text(xy, s, font=font, fill=fill, anchor=anchor)

# ---------------------------------------------------------------- stories
# (num, region, kicker, sure, headline, body, scene)
TILES_BIG = [
    (1, "N. AMERICA", "NEW YORK · N. AMERICA · WEATHER", "CONFIRMED",
     "Thanksgiving storm leaves nearly a million Americans without power",
     "Floods and gales hit both coasts; Macy's 100th parade, put off for the first time, now marches on Saturday. BBC, Reuters",
     "storm", "WHY IT MATTERS · It lands on America's busiest travel day."),
    (2, "N. AMERICA", "WASHINGTON · N. AMERICA · TRADE", "OFFICIAL",
     "US proposes new tariffs on 14 partners",
     "Section 301 duties of 15-25% proposed on China, the EU, India, Japan and 10 more; talks come first. USTR, AP",
     "tariffs", "WHY IT MATTERS · Import prices could rise within months."),
    (3, "EUROPE", "BRUSSELS · EUROPE · EU SUMMIT", "OFFICIAL",
     "EU leaders end 12-hour summit with no budget deal",
     "No accord on the EUR 1.6tn 2028-34 budget or a EUR 45bn Ukraine loan; De Cos picked to run the ECB. Reuters",
     "eu", "WHY IT MATTERS · Ukraine's next-year funding is in doubt."),
]
TILES_SMALL = [
    (4, "MIDDLE EAST", "KUWAIT · MIDDLE EAST", "CONFIRMED",
     "Drone shrapnel kills two Italian technicians in Kuwait",
     "The Rheinmetall men died after Iranian drones were intercepted; Iran denies a role. BBC",
     "kuwait"),
    (5, "AFRICA", "EASTERN DR CONGO · AFRICA", "OFFICIAL",
     "Congo's Ebola outbreak passes 12,000 cases",
     "Now the second-largest Ebola outbreak ever recorded; fighting forces some responders out. Reuters, NPR",
     "ebola"),
    (6, "SE ASIA", "BOGOR · SE ASIA", "OFFICIAL",
     "Bogor mine flood: 13 dead confirmed, 13 still missing",
     "Rescuers dig at the flooded Pongkor gold mine, which officials say was unauthorised. AP, Basarnas",
     "bogor"),
    (7, "SE ASIA", "BANGKOK · SE ASIA", "CONFIRMED",
     "Blast and fire hit a Bangkok oil depot",
     "Seven hurt, four critically, in the Bangchak depot explosion; homes and a school evacuated. BBC, CNA",
     "bangkok"),
    (8, "EUROPE", "KHARKIV · EUROPE", "CONFIRMED",
     "Russian strikes kill at least three in Ukraine",
     "Homes and a school hit in Kharkiv in a wave of missiles and 113 drones. Euronews, Reuters",
     "ukraine"),
    (9, "MIDDLE EAST", "GAZA · MIDDLE EAST", "OFFICIAL",
     "Israel threatens to displace a million Gazans",
     "Defence minister Katz sets the threat unless Hamas disarms; overnight strikes kill eight. France 24",
     "gaza"),
    (10, "MIDDLE EAST", "STRAIT OF HORMUZ · MARITIME", "CLAIM",
     "Iran's Guards say two tankers hit mines in the strait",
     "The Guards say the ships took an unauthorised route near Khasab; not independently confirmed. Tasnim",
     "hormuz"),
    (11, "EAST ASIA", "PYONGYANG · EAST ASIA", "OFFICIAL",
     "Kim calls for wider deployment of tactical nukes",
     "Denying the North's nuclear status is 'a declaration of war', he says. KCNA",
     "kim"),
    (12, "EAST ASIA", "SEOUL · EAST ASIA", "OFFICIAL",
     "Bank of Korea lifts rates to 3.25%",
     "A 25-point hike as AI chip exports boom; the growth outlook is lifted too. Yonhap, Reuters",
     "bok"),
    (13, "EAST ASIA", "HONG KONG · EAST ASIA", "CONFIRMED",
     "Hong Kong remembers 168 killed in Tai Po fire",
     "One year on, flowers and prayers at Wang Fuk Court. SCMP, Euronews",
     "taipo"),
]
# (num, region, text)
LIST = [
    (14, "EUROPE", "Madrid: Spain to hold snap elections on Sunday"),
    (15, "EUROPE", "London: UK-EU treaty texts out, with a 10-year exit clause"),
    (16, "EUROPE", "London: Net migration falls to 77,000, lowest since 1997"),
    (17, "EUROPE", "Paris: Depardieu ordered to stand trial for rape"),
    (18, "EUROPE", "Paris: Surprise Eurostar strike strands travellers"),
    (19, "EUROPE", "Warsaw: Poland takes two more F-35s; its fleet reaches 12"),
    (20, "EUROPE", "Ibiza: Diesel tanker sinks; one crew member dies"),
    (21, "EUROPE", "Canary Islands: 2,000 migrants arrive in a one-day record"),
    (22, "SE ASIA", "Naypyitaw: Myanmar won't fully obey ICJ genocide ruling"),
    (23, "SOUTH ASIA", "Dhaka: Police fire tear gas at garment-wage protests"),
    (24, "SOUTH ASIA", "New Delhi: India asks Netflix to drop a Pakistani drama"),
    (25, "SOUTH ASIA", "Kathmandu: Nepal to declare 4,000 flood missing dead"),
    (26, "AFRICA", "Nairobi: Court halts US-backed Ebola quarantine site"),
    (27, "AFRICA", "Bissau: Junta delays elections until 2028"),
    (28, "AFRICA", "Conakry: Guinea orders clean-up of its rubbish-choked capital"),
    (29, "AFRICA", "Edo, Nigeria: Gunmen open fire at a Peter Obi rally"),
    (30, "MIDDLE EAST", "Jazan: Projectile hits refinery, killing a Nepalese worker"),
    (31, "MIDDLE EAST", "Baghdad: Court jails 8 French nationals for life over IS"),
    (32, "MIDDLE EAST", "Duhok: Hundreds of Kurds protest Baghdad oil move"),
    (33, "MIDDLE EAST", "Jerusalem: Eisenkot strikes coalition deal with Democrats"),
    (34, "AFRICA", "Cairo: Driver held after Ring Road tanker fire; toll 31"),
    (35, "MIDDLE EAST", "Sanaa: Blast as coalition intercepts missiles and drones"),
    (36, "MIDDLE EAST", "Hasakah: ISIL suicide attack kills two security personnel"),
    (37, "EUROPE", "Zaporizhia: Ukrainian drone attack kills five"),
    (38, "EUROPE", "Savasleyka: Ukraine says it damaged five jets at airbase"),
    (39, "N. AMERICA", "Puerto Rico: Supreme Court cancels Luma power contract"),
    (40, "LATIN AMERICA", "Caracas: Venezuela states $237.5bn debt in restructuring"),
    (41, "LATIN AMERICA", "Mexico City: Mexico seeks US talks on SpaceX airspace"),
    (42, "OCEANIA", "Canberra: Australia set to miss 2035 emissions target"),
    (43, "OCEANIA", "Flinders Island: Bushfire razes at least six homes"),
    (44, "N. AMERICA", "Washington: Trump calls revised GDP data 'fake'"),
    (45, "SOUTH ASIA", "Kuno: Cheetah numbers climb to 62 in rewilding project"),
    (46, "EUROPE", "Warsaw: NATO sends AWACS to watch Polish airspace"),
    (47, "MIDDLE EAST", "Cairo: Qatar and Egypt's leaders discuss Gaza ceasefire"),
    (48, "EUROPE", "London: UK sanctions Houthi leaders over Saudi attacks"),
    (49, "EUROPE", "Ibiza: Diesel tanker sinks; one crew member dead"),
    (50, "AFRICA", "Zambia: Police ban planned opposition protest"),
]
KPIS = [
    ("~1m", "US customers without power"),
    ("14", "partners face new US tariffs"),
    ("12,000+", "Ebola cases in DR Congo"),
    ("3.25%", "Bank of Korea's new rate"),
    ("13", "dead confirmed in Bogor mine"),
    ("EUR 45bn", "Ukraine loan left unagreed"),
]
TIMELINE = [
    ("00:51", "Korea lifts rate to 3.25%"),
    ("02:03", "Kim's tactical-nuke call"),
    ("07:31", "Bogor toll confirmed at 13"),
    ("08:27", "Bangkok depot blast"),
    ("11:55", "Guards: tankers hit mines"),
    ("13:19", "Two Italians die in Kuwait"),
    ("19:21", "Jazan refinery hit"),
]
DATE_CHECK = ("Every story happened or was first reported on Thursday 26 November 2026 in some time zone; read to 24:00 UTC. "
              "Older, so context only: the Cairo Ring Road tanker fire (Wed 25 Nov - Thursday's news is the driver's detention and the confirmed toll of 31), "
              "Shenzhou-24's docking at Tiangong (25 Nov), the UK energy price-cap rise (announced 25 Nov) and the COP31 collapse (Sun 22 Nov).")

# ---------------------------------------------------------------- scenes
def scene_img(w, h, bg):
    im = Image.new("RGB", (w, h), bg)
    return im, ImageDraw.Draw(im)

def sc_storm(w, h):
    im, d = scene_img(w, h, (38, 48, 74))
    for i in range(7):  # skyline
        bw = w // 9
        x = i * bw + 4
        bh = h * (0.34 + 0.09 * ((i * 37) % 3))
        d.rectangle([x, h - bh, x + bw - 8, h], fill=(16, 20, 34))
    for x in range(6, w, 17):  # rain
        for y in range(4, h - 8, 21):
            d.line([x, y, x - 3, y + 8], fill=(140, 165, 200), width=1)
    # grounded parade balloon
    bx, by = int(w * 0.66), int(h * 0.30)
    d.ellipse([bx - 34, by - 22, bx + 34, by + 22], fill=(196, 60, 60))
    d.polygon([(bx - 10, by + 20), (bx + 10, by + 20), (bx + 4, by + 34), (bx - 4, by + 34)], fill=(120, 40, 40))
    d.line([bx - 30, by + 16, bx - 52, h - 6], fill=(200, 200, 200), width=1)
    d.line([bx + 30, by + 16, bx + 52, h - 6], fill=(200, 200, 200), width=1)
    # snapped power pole
    px = int(w * 0.16)
    d.line([px, h, px + 10, int(h * 0.36)], fill=(90, 70, 50), width=4)
    d.line([px + 10, int(h * 0.36), px + 30, int(h * 0.52)], fill=(90, 70, 50), width=3)
    d.line([px - 8, int(h * 0.44), px + 26, int(h * 0.44)], fill=(90, 70, 50), width=3)
    text(d, (46, 6), "~1M WITHOUT POWER", SANS_B(13), (255, 214, 90))
    text(d, (8, h - 16), "100TH PARADE -> SAT 28 NOV", SANS_B(10), (230, 235, 245))
    return im

def sc_tariffs(w, h):
    im, d = scene_img(w, h, (226, 232, 238))
    blocks = [("CHINA", "20%", (178, 34, 44)), ("INDIA", "25%", (224, 122, 26)),
              ("EU", "15%", (33, 64, 140)), ("JAPAN", "15%", (90, 90, 96))]
    bw = (w - 44) // 4 - 6
    for i, (name, rate, col) in enumerate(blocks):
        x = 40 + i * (bw + 6)
        d.rectangle([x, 10, x + bw, 62], fill=col)
        text(d, (x + bw / 2, 20), name, SANS_B(13), (255, 255, 255), "ma")
        text(d, (x + bw / 2, 38), rate, SANS_B(17), (255, 255, 255), "ma")
    # container ship
    sy = h - 34
    d.polygon([(14, sy), (w - 30, sy), (w - 52, h - 8), (34, h - 8)], fill=(40, 46, 58))
    for i, col in enumerate([(178, 34, 44), (33, 64, 140), (224, 122, 26), (23, 94, 52), (90, 90, 96)]):
        x = 44 + i * 34
        d.rectangle([x, sy - 16, x + 30, sy - 2], fill=col)
    d.rectangle([w - 92, sy - 26, w - 66, sy - 2], fill=(230, 233, 238), outline=(90, 90, 96))
    return im

def sc_eu(w, h):
    im, d = scene_img(w, h, (24, 44, 92))
    cx, cy, r = int(w * 0.30), int(h * 0.52), int(h * 0.34)
    for k in range(12):
        a = 2 * math.pi * k / 12 - math.pi / 2
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d.polygon([(x, y - 6), (x + 2, y - 1), (x + 6, y - 1), (x + 3, y + 2), (x + 4, y + 6), (x, y + 3), (x - 4, y + 6), (x - 3, y + 2), (x - 6, y - 1), (x - 2, y - 1)], fill=(245, 197, 66))
    text(d, (cx, cy), "EU", SERIF_B(26), (255, 255, 255), "mm")
    # clock
    kx, ky, kr = int(w * 0.68), int(h * 0.46), int(h * 0.30)
    d.ellipse([kx - kr, ky - kr, kx + kr, ky + kr], fill=(240, 240, 240), outline=(10, 10, 10), width=2)
    d.line([kx, ky, kx, ky - kr + 7], fill=(10, 10, 10), width=3)
    d.line([kx, ky, kx + kr - 9, ky + 4], fill=(10, 10, 10), width=3)
    text(d, (kx, ky - kr - 15), "12+ HOURS", SANS_B(11), (255, 255, 255), "ma")
    d.rectangle([w - 96, h - 30, w - 8, h - 8], fill=(178, 34, 44))
    text(d, (w - 52, h - 19), "NO DEAL", SANS_B(12), (255, 255, 255), "mm")
    text(d, (8, h - 16), "EUR 1.6TN BUDGET 2028-34", SANS_B(10), (200, 214, 240))
    return im

def sc_kuwait(w, h):
    im, d = scene_img(w, h, (216, 188, 138))
    d.rectangle([0, int(h * 0.78), w, h], fill=(188, 156, 104))
    # AA gun + radar
    gx = int(w * 0.30)
    d.polygon([(gx - 16, h - 8), (gx + 16, h - 8), (gx + 8, int(h * 0.62)), (gx - 8, int(h * 0.62))], fill=(70, 74, 60))
    d.line([gx, int(h * 0.62), gx + 26, int(h * 0.30)], fill=(50, 52, 44), width=4)
    d.line([gx - 30, int(h * 0.56), gx - 30, int(h * 0.30)], fill=(50, 52, 44), width=2)
    d.arc([gx - 44, int(h * 0.16), gx - 16, int(h * 0.44)], 300, 60, fill=(50, 52, 44), width=2)
    # smoke plume + falling shrapnel
    d.ellipse([int(w * 0.56), int(h * 0.06), int(w * 0.70), int(h * 0.24)], fill=(120, 104, 78))
    d.ellipse([int(w * 0.62), int(h * 0.02), int(w * 0.74), int(h * 0.16)], fill=(138, 122, 94))
    for i in range(5):
        sx, sy = int(w * (0.66 + 0.045 * i)), int(h * (0.44 + 0.09 * i))
        d.ellipse([sx, sy, sx + 3, sy + 3], fill=(60, 50, 36))
    # drone + intercept burst
    dx, dy = int(w * 0.80), int(h * 0.30)
    d.polygon([(dx - 16, dy), (dx + 16, dy), (dx + 5, dy + 6), (dx - 5, dy + 6)], fill=(40, 40, 44))
    d.line([dx - 22, dy - 6, dx + 22, dy - 6], fill=(40, 40, 44), width=2)
    for a in range(0, 360, 45):
        x2 = dx + 16 * math.cos(math.radians(a)); y2 = dy + 16 * math.sin(math.radians(a))
        d.line([dx, dy, x2, y2], fill=(240, 160, 40), width=2)
    text(d, (w - 8, h - 15), "KUWAIT", SANS_B(10), (90, 60, 20), "ra")
    text(d, (40, 6), "AIR-DEFENCE SITE", SANS_B(9), (90, 60, 20))
    return im

def sc_ebola(w, h):
    im, d = scene_img(w, h, (240, 236, 224))
    # congo-ish blob
    pts = [(30, 18), (58, 8), (76, 20), (80, 44), (70, 52), (74, 68), (50, 72), (34, 58), (22, 40)]
    pts = [(x * w / 175, y * h / 80 + 5) for x, y in pts]
    d.polygon(pts, fill=(196, 178, 128), outline=(120, 100, 60))
    d.ellipse([w * 0.26, h * 0.40, w * 0.32, h * 0.54], fill=(178, 34, 44))
    # small quarantine tent, bottom left
    tx, ty = int(w * 0.13), int(h * 0.88)
    d.polygon([(tx - 13, ty + 5), (tx + 13, ty + 5), (tx, ty - 8)], fill=(240, 240, 240), outline=(150, 40, 40))
    d.rectangle([tx - 2, ty, tx + 2, ty + 5], fill=(178, 34, 44))
    text(d, (w - 10, 6), "12,000+", SERIF_B(24), (178, 34, 44), "ra")
    text(d, (w - 10, 34), "CASES", SANS_B(11), INK, "ra")
    return im

def sc_bogor(w, h):
    im, d = scene_img(w, h, (52, 66, 60))
    # shaft + water
    d.rectangle([int(w * 0.08), int(h * 0.20), int(w * 0.40), h - 6], fill=(24, 28, 26))
    d.rectangle([int(w * 0.08), int(h * 0.58), int(w * 0.40), h - 6], fill=(38, 92, 128))
    for i in range(4):
        x = int(w * (0.12 + 0.07 * i))
        d.line([x, int(h * 0.66), x + 14, int(h * 0.66)], fill=(90, 150, 200), width=2)
    # headframe
    d.line([int(w * 0.24), int(h * 0.20), int(w * 0.24), 4], fill=(200, 190, 160), width=3)
    d.line([int(w * 0.10), int(h * 0.20), int(w * 0.38), int(h * 0.20)], fill=(200, 190, 160), width=3)
    # winch cable + bucket going down the shaft
    d.line([int(w * 0.24), 6, int(w * 0.24), int(h * 0.40)], fill=(220, 214, 190), width=1)
    d.rectangle([int(w * 0.24) - 4, int(h * 0.40), int(w * 0.24) + 4, int(h * 0.40) + 6], fill=(200, 160, 60))
    # rescuers with lamps
    for i, fx in enumerate((0.58, 0.74)):
        x, y = int(w * fx), int(h * 0.52)
        d.ellipse([x - 5, y - 16, x + 5, y - 6], fill=(240, 200, 90))
        d.line([x, y - 6, x, y + 14], fill=(240, 120, 40), width=4)
        d.polygon([(x + 4, y - 12), (x + 30, y - 2), (x + 4, y + 2)], fill=(255, 240, 170))
    text(d, (w - 8, 6), "PONGKOR", SANS_B(10), (230, 235, 230), "ra")
    text(d, (8, h - 14), "13 STILL MISSING", SANS_B(9), (255, 214, 90))
    return im

def sc_bangkok(w, h):
    im, d = scene_img(w, h, (240, 226, 208))
    for i, tx in enumerate((0.16, 0.40)):
        x = int(w * tx)
        d.rectangle([x, int(h * 0.40), x + 44, int(h * 0.82)], fill=(208, 210, 214), outline=(120, 124, 130))
        d.ellipse([x, int(h * 0.34), x + 44, int(h * 0.48)], fill=(222, 224, 228), outline=(120, 124, 130))
    # fireball + smoke
    fx, fy = int(w * 0.80), int(h * 0.40)
    for r, col in ((26, (216, 84, 30)), (18, (240, 130, 30)), (10, (250, 190, 60))):
        d.ellipse([fx - r, fy - r, fx + r, fy + r], fill=col)
    for i in range(3):
        sx = fx - 10 + i * 16
        d.ellipse([sx, fy - 44 - i * 6, sx + 26, fy - 16 - i * 6], fill=(120, 118, 116))
    d.rectangle([0, int(h * 0.84), w, h], fill=(168, 160, 148))
    text(d, (36, 6), "BANGCHAK DEPOT", SANS_B(10), INK)
    return im

def sc_ukraine(w, h):
    im, d = scene_img(w, h, (26, 30, 52))
    for i in range(5):
        bw = w // 7
        x = i * bw + 3
        bh = h * (0.30 + 0.08 * ((i * 29) % 3))
        d.rectangle([x, h - bh, x + bw - 7, h], fill=(12, 14, 24))
        for wx in range(x + 4, x + bw - 10, 8):
            for wy in range(int(h - bh) + 5, h - 8, 10):
                if (wx * 7 + wy) % 3:
                    d.rectangle([wx, wy, wx + 3, wy + 4], fill=(250, 200, 90))
    # missile trails
    for sx, ex in ((0.15, 0.52), (0.42, 0.70), (0.66, 0.86)):
        d.line([int(w * sx), 4, int(w * ex), int(h * 0.52)], fill=(250, 170, 80), width=2)
        exx, eyy = int(w * ex), int(h * 0.52)
        d.ellipse([exx - 7, eyy - 7, exx + 7, eyy + 7], fill=(250, 190, 80))
    text(d, (36, 6), "KHARKIV · OVERNIGHT", SANS_B(9), (230, 235, 245))
    text(d, (w - 8, h - 14), "113 DRONES", SANS_B(9), (250, 170, 80), "ra")
    return im

def sc_gaza(w, h):
    im, d = scene_img(w, h, (238, 230, 214))
    # strip shape
    pts = [(w * 0.16, h * 0.10), (w * 0.30, h * 0.10), (w * 0.36, h * 0.90), (w * 0.20, h * 0.90)]
    d.polygon(pts, fill=(206, 188, 150), outline=(140, 120, 84))
    text(d, (w * 0.26, h * 0.5), "GAZA", SANS_B(10), (90, 74, 40), "mm")
    # tents
    for i in range(3):
        x, y = int(w * (0.48 + 0.13 * i)), int(h * (0.56 + 0.10 * (i % 2)))
        d.polygon([(x - 13, y + 8), (x + 13, y + 8), (x, y - 8)], fill=(240, 240, 240), outline=(150, 148, 140))
    for i, fx in enumerate((0.60, 0.82)):
        x, y = int(w * fx), int(h * (0.86 - 0.05 * i))
        d.polygon([(x - 9, y + 5), (x + 9, y + 5), (x, y - 6)], fill=(232, 230, 224), outline=(150, 148, 140))
    text(d, (w - 8, 8), "1,000,000", SERIF_B(19), (178, 34, 44), "ra")
    text(d, (w - 8, h - 14), "THREATENED WITH DISPLACEMENT", SANS_B(8), INK, "ra")
    return im

def sc_hormuz(w, h):
    im, d = scene_img(w, h, (196, 220, 232))
    d.rectangle([0, int(h * 0.72), w, h], fill=(120, 168, 200))
    # land masses
    d.polygon([(0, int(h * 0.72)), (0, int(h * 0.30)), (int(w * 0.34), int(h * 0.44)), (int(w * 0.30), int(h * 0.72))], fill=(206, 188, 150))
    d.polygon([(w, int(h * 0.72)), (w, int(h * 0.22)), (int(w * 0.62), int(h * 0.40)), (int(w * 0.68), int(h * 0.72))], fill=(206, 188, 150))
    # second, smaller tanker behind
    t2x, t2y = int(w * 0.30), int(h * 0.52)
    d.polygon([(t2x - 15, t2y), (t2x + 15, t2y), (t2x + 10, t2y + 5), (t2x - 10, t2y + 5)], fill=(120, 60, 60))
    d.rectangle([t2x - 8, t2y - 4, t2x + 6, t2y], fill=(80, 84, 90))
    # tanker
    tx, ty = int(w * 0.47), int(h * 0.60)
    d.polygon([(tx - 26, ty), (tx + 26, ty), (tx + 18, ty + 9), (tx - 18, ty + 9)], fill=(150, 40, 40))
    d.rectangle([tx - 14, ty - 7, tx + 12, ty], fill=(60, 64, 70))
    # mine
    mx, my = int(w * 0.84), int(h * 0.84)
    d.ellipse([mx - 7, my - 7, mx + 7, my + 7], fill=(30, 32, 38))
    for a in range(0, 360, 60):
        d.line([mx, my, mx + 11 * math.cos(math.radians(a)), my + 11 * math.sin(math.radians(a))], fill=(30, 32, 38), width=2)
    text(d, (36, 6), "STRAIT OF HORMUZ", SANS_B(9), INK)
    text(d, (6, h - 12), "IRGC CLAIM", SANS_B(9), (150, 40, 120))
    return im

def sc_kim(w, h):
    im, d = scene_img(w, h, (30, 36, 58))
    # missile on launcher
    cx = int(w * 0.5)
    d.polygon([(cx - 7, int(h * 0.66)), (cx - 7, int(h * 0.18)), (cx, int(h * 0.06)), (cx + 7, int(h * 0.18)), (cx + 7, int(h * 0.66))], fill=(226, 228, 232))
    d.rectangle([cx - 20, int(h * 0.66), cx + 20, int(h * 0.78)], fill=(90, 96, 104))
    d.ellipse([cx - 22, int(h * 0.78), cx - 8, int(h * 0.92)], fill=(40, 42, 48))
    d.ellipse([cx + 8, int(h * 0.78), cx + 22, int(h * 0.92)], fill=(40, 42, 48))
    sx, sy = int(w * 0.82), int(h * 0.22)
    d.polygon([(sx, sy - 9), (sx + 3, sy - 2), (sx + 9, sy - 2), (sx + 4, sy + 2), (sx + 6, sy + 8), (sx, sy + 4), (sx - 6, sy + 8), (sx - 4, sy + 2), (sx - 9, sy - 2), (sx - 3, sy - 2)], fill=(245, 197, 66))
    # parade soldiers along the bottom right
    for i in range(4):
        px = int(w * (0.64 + 0.085 * i)); py = int(h * 0.86)
        d.ellipse([px - 2, py - 9, px + 2, py - 5], fill=(200, 205, 215))
        d.rectangle([px - 2, py - 5, px + 2, py + 3], fill=(160, 166, 178))
    text(d, (8, h - 15), "TACTICAL NUKES", SANS_B(10), (255, 214, 90))
    text(d, (36, 6), "PYONGYANG", SANS_B(9), (200, 208, 226))
    return im

def sc_bok(w, h):
    im, d = scene_img(w, h, (238, 242, 246))
    # bank building at left: pediment + three columns
    bx = 8
    d.polygon([(bx, int(h * 0.34)), (bx + 17, int(h * 0.20)), (bx + 34, int(h * 0.34))], fill=(120, 130, 145))
    for i in range(3):
        cx = bx + 4 + i * 11
        d.rectangle([cx, int(h * 0.38), cx + 5, int(h * 0.82)], fill=(120, 130, 145))
    d.rectangle([bx, int(h * 0.84), bx + 34, int(h * 0.90)], fill=(120, 130, 145))
    # rising chart
    pts = [(52, int(h * 0.78)), (int(w * 0.38), int(h * 0.66)), (int(w * 0.58), int(h * 0.70)), (int(w * 0.80), int(h * 0.40))]
    d.line(pts, fill=(21, 78, 132), width=3)
    ex, ey = pts[-1]
    d.polygon([(ex, ey), (ex - 12, ey + 1), (ex - 3, ey + 10)], fill=(21, 78, 132))
    for x in range(10, w, 26):
        d.line([x, int(h * 0.86), x, int(h * 0.90)], fill=(170, 178, 188), width=1)
    text(d, (w - 8, 6), "3.25%", SERIF_B(24), (178, 34, 44), "ra")
    text(d, (w - 8, 34), "+25 POINTS", SANS_B(10), INK, "ra")
    text(d, (52, h - 14), "BANK OF KOREA", SANS_B(9), GREY)
    return im

def sc_taipo(w, h):
    im, d = scene_img(w, h, (44, 42, 54))
    # tower silhouette
    tx = int(w * 0.16)
    d.rectangle([tx, int(h * 0.10), tx + 40, h - 8], fill=(18, 17, 24))
    for wx in range(tx + 5, tx + 36, 9):
        for wy in range(int(h * 0.16), h - 16, 11):
            if (wx + wy) % 3:
                d.rectangle([wx, wy, wx + 4, wy + 5], fill=(120, 112, 96))
    # candles + flowers
    for i in range(5):
        x = int(w * (0.48 + 0.09 * i)); y = int(h * 0.80)
        d.rectangle([x, y - 10, x + 4, y + 4], fill=(240, 238, 230))
        d.ellipse([x, y - 15, x + 4, y - 9], fill=(250, 180, 60))
    for i in range(3):
        x = int(w * (0.50 + 0.12 * i)); y = int(h * 0.50)
        d.ellipse([x - 6, y - 4, x + 6, y + 4], fill=(226, 130, 160))
        d.ellipse([x - 3, y - 6, x + 5, y + 2], fill=(240, 170, 190))
    text(d, (w - 8, 6), "168", SERIF_B(22), (255, 255, 255), "ra")
    text(d, (8, h - 14), "WANG FUK COURT", SANS_B(8), (220, 218, 226))
    return im

SCENES = {
    "storm": sc_storm, "tariffs": sc_tariffs, "eu": sc_eu, "kuwait": sc_kuwait,
    "ebola": sc_ebola, "bogor": sc_bogor, "bangkok": sc_bangkok, "ukraine": sc_ukraine,
    "gaza": sc_gaza, "hormuz": sc_hormuz, "kim": sc_kim, "bok": sc_bok, "taipo": sc_taipo,
}

# ---------------------------------------------------------------- map
MAP_ROWS = [
    "                                                                                        ",
    "        #########                                                                       ",
    "     ###############            ##    ################################################    ",
    "   #################         #####  ##################################################  ",
    "  ##################          ##   #################  ##############################    ",
    "   ################              ######################## #########################     ",
    "    ##############               ######################  #######################        ",
    "     ############                 ####################     ##################           ",
    "      ##########                   #################        ################            ",
    "       ########                     ###############          #############              ",
    "        ######                       ############             ##########                ",
    "         #####                        ##########               ########                 ",
    "          ####                         ########                #######                  ",
    "          #####                         ######                  ######    ##            ",
    "           ####                          ####                    #####  ######          ",
    "           #####                         ####                     ############          ",
    "            ####                         ####                      ################     ",
    "            #####                        ####                       ################    ",
    "             ####                        #####                       ##############     ",
    "             #####                       ######                        ##########       ",
    "              ####                       #######                        ########        ",
    "              #####                      ########                        ######         ",
    "               ####                      #########                        ####          ",
    "               #####                     ##########                       ##            ",
    "                ####                     ###########                   #########        ",
    "                #####                     ##########                  ############      ",
    "                 ###                       ########                    ##########       ",
    "                 ##                         ######                      ########        ",
    "                                            #####                        ######         ",
    "                                            ####                          ####          ",
    "                                            ###                            ##           ",
    "                                            ##                                                  ",
]
PINS = {  # tile number -> (x fraction, y fraction) on the map box
    1: (0.178, 0.222), 2: (0.138, 0.288), 3: (0.475, 0.20), 4: (0.585, 0.36),
    5: (0.545, 0.55), 6: (0.775, 0.62), 7: (0.745, 0.47), 8: (0.560, 0.21),
    9: (0.552, 0.345), 10: (0.615, 0.385), 11: (0.815, 0.27), 12: (0.838, 0.30),
    13: (0.788, 0.41),
}
REGION_COL = {
    "EUROPE": (33, 64, 140), "MIDDLE EAST": (176, 108, 18), "AFRICA": (150, 84, 160),
    "EAST ASIA": (178, 34, 44), "SE ASIA": (23, 120, 90), "SOUTH ASIA": (200, 90, 40),
    "N. AMERICA": (21, 78, 132), "LATIN AMERICA": (90, 140, 60), "OCEANIA": (60, 130, 160),
}

def draw_map(d, x0, y0, w, h):
    rows = len(MAP_ROWS); cols = max(len(r) for r in MAP_ROWS)
    cw, chh = w / cols, h / rows
    for ri, row in enumerate(MAP_ROWS):
        for ci, c in enumerate(row):
            if c == "#":
                cx, cy = x0 + ci * cw, y0 + ri * chh
                d.ellipse([cx, cy, cx + 2.6, cy + 2.6], fill=(168, 172, 178))
                d.ellipse([cx + cw / 2, cy + chh / 2, cx + cw / 2 + 2.2, cy + chh / 2 + 2.2], fill=(178, 182, 188))
    for num, (fx, fy) in PINS.items():
        px, py = x0 + fx * w, y0 + fy * h
        tile = next(t for t in TILES_BIG + TILES_SMALL if t[0] == num)
        col = REGION_COL[tile[1]]
        d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=col)
        text(d, (px, py - 1), str(num), SANS_B(9), (255, 255, 255), "mm")

# ---------------------------------------------------------------- tiles
def chip(d, x, y, word):
    f = SANS_B(9)
    wdt = d.textlength(word, font=f) + 10
    d.rectangle([x, y, x + wdt, y + 14], fill=CHIP[word])
    text(d, (x + 5, y + 2), word, f, (255, 255, 255))
    return wdt

def tile_big(d, page, x, y, w, h, t):
    num, region, kicker, sure, head, body, scene, wim = t
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 198, 190))
    sim = SCENES[scene](w - 2, 118)
    page.paste(sim, (x + 1, y + 1))
    d.ellipse([x + 8, y + 8, x + 34, y + 34], fill=RED)
    text(d, (x + 21, y + 20), str(num), SANS_B(14), (255, 255, 255), "mm")
    ky = y + 124
    text(d, (x + 10, ky), kicker, SANS_B(9), GREY)
    chip(d, x + w - 76, ky - 2, sure)
    lines = wrap(d, head, SERIF_B(16), w - 20)[:3]
    for i, ln in enumerate(lines):
        text(d, (x + 10, ky + 15 + i * 19), ln, SERIF_B(16), INK)
    by = ky + 15 + len(lines) * 19 + 2
    blines = wrap(d, body, SANS(10), w - 20)[:2]
    for i, ln in enumerate(blines):
        text(d, (x + 10, by + i * 12), ln, SANS(10), (52, 54, 60))
    text(d, (x + 10, by + len(blines) * 12 + 3), wim, SANS_B(9), RED)

def tile_small(d, page, x, y, w, h, t):
    num, region, kicker, sure, head, body, scene = t
    d.rectangle([x, y, x + w, y + h], fill=(255, 255, 255), outline=(200, 198, 190))
    sim = SCENES[scene](w - 2, 44)
    page.paste(sim, (x + 1, y + 1))
    d.ellipse([x + 5, y + 5, x + 25, y + 25], fill=RED)
    text(d, (x + 15, y + 14), str(num), SANS_B(10), (255, 255, 255), "mm")
    ky = y + 49
    text(d, (x + 7, ky), kicker, SANS_B(7), GREY)
    chip(d, x + w - 66, ky - 1, sure)
    lines = wrap(d, head, SERIF_B(11), w - 14)[:3]
    for i, ln in enumerate(lines):
        text(d, (x + 7, ky + 12 + i * 12), ln, SERIF_B(11), INK)
    by = ky + 12 + len(lines) * 12 + 1
    for i, ln in enumerate(wrap(d, body, SANS(8), w - 14)[:2]):
        text(d, (x + 7, by + i * 10), ln, SANS(8), (52, 54, 60))

# ---------------------------------------------------------------- page
def main():
    page = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(page)
    # top strip
    d.rectangle([0, 0, W, 24], fill=NAVY)
    text(d, (14, 5), "THE WORLD IN ONE DAY", SANS_B(12), (255, 255, 255))
    text(d, (W - 14, 5), "50 STORIES · NINE REGIONS · ALL FROM THURSDAY 26 NOVEMBER 2026", SANS_B(11), (200, 214, 240), "ra")
    # date
    text(d, (14, 34), "Thursday 26 November 2026", SERIF_B(56), NAVY)
    text(d, (W - 14, 108), "Day 330 of 2026 · all times UTC", SANS(10), GREY, "ra")
    # sub-lead
    text(d, (14, 102), "Storm cuts power to nearly a million Americans on Thanksgiving · US proposes tariffs on 14 partners · Ebola in Congo passes 12,000 cases",
         SANS_B(12), RED)
    d.line([14, 122, W - 14, 122], fill=NAVY, width=2)
    # KPI strip
    kw = (W - 28) / 6
    for i, (num, lab) in enumerate(KPIS):
        x = 14 + i * kw
        if i: d.line([x - 6, 128, x - 6, 162], fill=(200, 198, 190), width=1)
        text(d, (x, 126), num, SERIF_B(21), RED if i % 2 == 0 else NAVY)
        for j, ln in enumerate(wrap(d, lab, SANS(9), kw - 14)[:2]):
            text(d, (x, 152 + j * 11), ln, SANS(9), GREY)
    # region tabs (counts computed from the data)
    counts = {}
    for t in TILES_BIG + TILES_SMALL: counts[t[1]] = counts.get(t[1], 0) + 1
    for _, r, _ in LIST: counts[r] = counts.get(r, 0) + 1
    order = ["EUROPE", "MIDDLE EAST", "AFRICA", "EAST ASIA", "SE ASIA", "SOUTH ASIA", "N. AMERICA", "LATIN AMERICA", "OCEANIA"]
    tx = 14
    for r in order:
        label = f"{r} {counts.get(r, 0)}"
        f = SANS_B(10)
        wdt = d.textlength(label, font=f) + 16
        d.rectangle([tx, 172, tx + wdt, 190], fill=REGION_COL[r])
        text(d, (tx + 8, 175), label, f, (255, 255, 255))
        tx += wdt + 5
    # timeline
    text(d, (14, 198), "THE DAY IN UTC", SANS_B(10), NAVY)
    tw = (W - 28) / len(TIMELINE)
    d.line([14, 216, W - 14, 216], fill=(170, 172, 178), width=1)
    for i, (tm, ev) in enumerate(TIMELINE):
        x = 14 + i * tw
        d.ellipse([x + 2, 213, x + 8, 219], fill=RED)
        text(d, (x, 222), tm, SANS_B(10), INK)
        for j, ln in enumerate(wrap(d, ev, SANS(8), tw - 8)[:2]):
            text(d, (x, 236 + j * 10), ln, SANS(8), GREY)
    # big tiles
    bw = int((W - 28 - 18) / 3)
    for i, t in enumerate(TILES_BIG):
        tile_big(d, page, 14 + i * (bw + 9), 258, bw, 236, t)
    # small tiles, two rows of five
    sw = int((W - 28 - 16) / 5)
    for i, t in enumerate(TILES_SMALL):
        row, col = divmod(i, 5)
        tile_small(d, page, 14 + col * (sw + 4), 502 + row * 132, sw, 124, t)
    # bottom: map + list
    text(d, (14, 766), "WHERE IT HAPPENED", SANS_B(11), NAVY)
    text(d, (150, 768), "pins = picture numbers, coloured by region", SANS(9), GREY)
    draw_map(d, 14, 784, 452, 162)
    lx = 486
    text(d, (lx, 766), "ALSO ON 26 NOVEMBER — 37 MORE STORIES", SANS_B(11), NAVY)
    colw = (W - lx - 14 - 12) / 2
    for ci in range(2):
        items = LIST[:19] if ci == 0 else LIST[19:]
        for ri, (num, region, txt) in enumerate(items):
            y = 784 + ri * 9.0
            x = lx + ci * (colw + 12)
            text(d, (x, y), str(num), SANS_B(8), REGION_COL[region])
            for j, ln in enumerate(wrap(d, txt, SANS(8), colw - 16)[:1]):
                text(d, (x + 15, y), ln, SANS(8), INK)
    # date check
    d.rectangle([14, 956, W - 14, 992], outline=RED, width=1)
    dl = wrap(d, "DATE CHECK  " + DATE_CHECK, SANS(8), W - 44)
    for i, ln in enumerate(dl[:3]):
        text(d, (24, 960 + i * 11), ln, SANS(8), (90, 40, 40))
    text(d, (14, 996), "HOW SURE  OFFICIAL an authority's own word · CONFIRMED two or more outlets · REPORTED one outlet so far · CLAIM one side's account, not verified",
         SANS(8), GREY)
    text(d, (14, 1008), "Sources: ABC · AP · BBC · CNA · Euronews · France 24 · Guardian · KCNA · NPR · Reuters · SCMP · Tasnim · USTR · Yonhap. Timeline: first report in those feeds. Pictures and map drawn in code.",
         SANS(8), GREY)
    page.save(OUT)
    print("wrote", OUT, os.path.getsize(OUT))

if __name__ == "__main__":
    main()
