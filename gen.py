#!/usr/bin/env python3
"""Render the 5 December 2026 news edition (1024x1024) with Pillow."""
from PIL import Image, ImageDraw, ImageFont
import textwrap

W = H = 1024
PAPER = (247, 243, 233)
INK = (24, 28, 34)
NAVY = (13, 42, 61)
TEAL = (10, 92, 96)
RED = (190, 32, 38)
GOLD = (222, 164, 44)
CREAM = (255, 251, 240)
GREY = (92, 98, 108)
LINE = (205, 198, 182)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put(draw, xy, text, font, fill=INK, width=None, leading=None, max_lines=9):
    x, y = xy
    lines = wrap(draw, text, font, width) if width else [text]
    step = leading or int(font.size * 1.18)
    for line in lines[:max_lines]:
        draw.text((x, y), line, font=font, fill=fill)
        y += step
    return y


def pill(draw, x, y, text, bg):
    font = F(SANS_B, 11)
    w = int(draw.textlength(text, font=font)) + 14
    draw.rounded_rectangle([x, y, x + w, y + 19], 9, fill=bg)
    draw.text((x + 7, y + 3), text, font=font, fill=(255, 255, 255))
    return x + w


STATUS_BG = {"CONFIRMED": TEAL, "REPORTED": (176, 116, 18), "CLAIM": RED}


def badge(draw, cx, cy, num, r=15):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    font = F(SANS_B, max(9, min(15 if num < 10 else 13, int(r * 1.05))))
    draw.text((cx, cy), str(num), font=font, fill=(255, 255, 255), anchor="mm")


def scene(draw, box, kind, seed):
    x0, y0, x1, y1 = box
    skies = [(28, 52, 92), (112, 62, 52), (24, 78, 84), (66, 48, 96),
             (140, 88, 40), (38, 70, 60), (90, 40, 58), (30, 60, 110)]
    sky = skies[seed % len(skies)]
    for i in range(24):
        t = i / 23
        col = tuple(int(sky[c] + (238 - sky[c]) * t * 0.55) for c in range(3))
        draw.rectangle([x0, y0 + (y1 - y0) * i / 24, x1, y0 + (y1 - y0) * (i + 1) / 24 + 1], fill=col)
    # sun / moon disc offset varies per scene
    sx = x0 + (x1 - x0) * (0.18 + 0.13 * (seed % 5))
    sy = y0 + (y1 - y0) * 0.30
    draw.ellipse([sx - 17, sy - 17, sx + 17, sy + 17], fill=(250, 214, 110))
    horizon = y1 - (y1 - y0) * 0.24
    # distant ridge
    pts = [(x0, horizon)]
    for i in range(1, 7):
        pts.append((x0 + (x1 - x0) * i / 6, horizon - ((seed * 7 + i * 13) % 26)))
    pts += [(x1, horizon), (x1, y1), (x0, y1)]
    draw.polygon(pts, fill=(34, 44, 52))
    draw.rectangle([x0, horizon + 6, x1, y1], fill=(22, 30, 38))
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if kind == "ballot":
        draw.rounded_rectangle([cx - 52, cy - 6, cx + 52, cy + 52], 6, fill=(240, 236, 224))
        draw.rectangle([cx - 30, cy + 4, cx + 30, cy + 12], fill=INK)
        for dx, col in [(-34, RED), (0, TEAL), (34, GOLD)]:
            draw.ellipse([cx + dx - 13, cy - 44, cx + dx + 13, cy - 18], fill=col, outline=(255, 255, 255), width=2)
    elif kind in ("drones", "missile"):
        for i in range(6):
            px = x0 + 26 + i * (x1 - x0 - 52) / 5
            py = y0 + 18 + ((i * 17 + seed * 5) % 34)
            draw.line([px - 9, py, px + 9, py], fill=(255, 255, 255), width=3)
            draw.line([px, py - 6, px, py + 6], fill=(255, 255, 255), width=3)
            draw.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
        for i in range(7):
            bx = x0 + 8 + i * (x1 - x0 - 16) / 7
            bh = 26 + ((i * 19 + seed) % 34)
            draw.rectangle([bx, horizon + 8 - bh, bx + (x1 - x0) / 9, horizon + 8], fill=(16, 22, 30))
    elif kind == "jet":
        draw.polygon([(cx - 70, cy + 16), (cx + 58, cy - 20), (cx + 78, cy - 8),
                      (cx + 10, cy + 8), (cx + 34, cy + 34), (cx - 6, cy + 22),
                      (cx - 44, cy + 38)], fill=(232, 238, 244))
        draw.ellipse([cx + 28, cy - 18, cx + 58, cy - 4], fill=TEAL)
        draw.line([x0 + 12, y1 - 18, x1 - 12, y1 - 18], fill=(120, 190, 205), width=5)
    elif kind in ("fire", "blast"):
        scale = min(1.0, (y1 - y0) / 150)
        for dx, hh, col in [(-38, 62, RED), (-12, 92, (240, 120, 30)), (16, 76, GOLD), (40, 48, RED)]:
            hh = hh * scale
            draw.polygon([(cx + dx - 20, horizon + 8), (cx + dx, horizon + 8 - hh),
                          (cx + dx + 20, horizon + 8)], fill=col)
        draw.rectangle([x0 + 18, horizon - 4, x1 - 18, horizon + 10], fill=(14, 18, 24))
    elif kind == "coin":
        r = min(44, (y1 - y0) * 0.40)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=GOLD, outline=(255, 240, 190), width=4)
        draw.text((cx, cy), "B", font=F(SANS_B, int(r * 1.15)), fill=(90, 58, 8), anchor="mm")
        pts = [(x0 + 14 + i * (x1 - x0 - 28) / 6, y0 + 22 + i * (y1 - y0 - 46) / 6 + (10 if i % 2 else -6)) for i in range(7)]
        draw.line(pts, fill=RED, width=5)
    elif kind == "tanker":
        draw.polygon([(x0 + 24, horizon - 6), (x1 - 24, horizon - 6), (x1 - 52, horizon + 18), (x0 + 52, horizon + 18)], fill=(30, 36, 44))
        draw.rectangle([cx - 58, horizon - 34, cx + 30, horizon - 6], fill=(150, 52, 44))
        draw.rectangle([cx + 36, horizon - 52, cx + 62, horizon - 6], fill=CREAM)
        draw.line([x0 + 8, y1 - 12, x1 - 8, y1 - 12], fill=(120, 190, 205), width=6)
    elif kind == "power":
        for i in range(3):
            px = x0 + (x1 - x0) * (0.25 + 0.25 * i)
            draw.line([px, y0 + 16, px - 24, horizon + 8], fill=(240, 240, 240), width=4)
            draw.line([px, y0 + 16, px + 24, horizon + 8], fill=(240, 240, 240), width=4)
            draw.line([px - 30, y0 + 34, px + 30, y0 + 34], fill=(240, 240, 240), width=4)
        draw.polygon([(cx + 8, y0 + 8), (cx - 14, cy + 8), (cx + 2, cy + 8), (cx - 10, horizon), (cx + 24, cy - 2), (cx + 6, cy - 2)], fill=GOLD)
    elif kind in ("prison", "mine", "forum", "podium"):
        top = max(y0 + 16, cy - 34)
        for i in range(5):
            bx = x0 + 16 + i * (x1 - x0 - 32) / 5
            draw.rectangle([bx, top, bx + 14, horizon + 8], fill=CREAM)
        draw.polygon([(x0 + 8, top), (cx, max(y0 + 3, cy - 66)), (x1 - 8, top)], fill=(240, 236, 224))
        draw.rectangle([x0 + 8, horizon + 2, x1 - 8, horizon + 10], fill=CREAM)
    draw.rectangle(box, outline=(0, 0, 0), width=1)


HEROES = [
    (1, "AFRICA · ELECTION", "Gambia votes as Barrow seeks a third term",
     "1.15M voters cast marbles among 7 candidates in a test of the incumbent.",
     "WHY: a rare marble ballot decides whether power changes hands.", "CONFIRMED", "Wire reports", "ballot"),
    (2, "EUROPE · WAR", "Russian barrage hits Kyiv and Kaniv overnight",
     "123 drones and 25 cruise missiles; 4 killed. Ukraine faces all-day power cuts.",
     "WHY: grid strikes widen the winter blackout risk.", "CONFIRMED", "Wire reports", "drones"),
    (3, "UNITED STATES · JUSTICE", "Fort Hood execution set for 1pm CST",
     "Hasan firing squad scheduled — first US military execution since 1961; 13 killed in 2009.",
     "WHY: a scheduled first in 65 years. Not yet carried out.", "CONFIRMED", "Wire reports", "prison"),
]

CARDS = [
    (4, "MIDDLE EAST", "Missile downed over Riyadh, 3rd night", "REPORTED", "Wire", "missile"),
    (5, "GULF · HORMUZ", "US F-16 down off Oman; pilot rescued", "CLAIM", "Wire", "jet"),
    (6, "CHINA · FUJIAN", "Tunnel truck fire kills 26", "CONFIRMED", "Wire", "fire"),
    (7, "PAKISTAN · MINE", "Reko Diq attack: 5 dead, hostages held", "REPORTED", "Wire", "mine"),
    (8, "MARKETS · CRYPTO", "Bitcoin below $50k, near $41–45k", "REPORTED", "Markets", "coin"),
    (9, "UKRAINE · GRID", "All-day power cuts after grid strikes", "CONFIRMED", "Wire", "power"),
    (10, "QATAR · DOHA", "Doha Forum opens amid Iran/US stalemate", "REPORTED", "Wire", "forum"),
    (11, "UAE · FUJAIRAH", "Tankers hit and on fire off Fujairah", "REPORTED", "Wire", "tanker"),
    (12, "RUSSIA · SAROV", "Sarov blast: 5 dead, radiation normal", "REPORTED", "Wire", "blast"),
    (13, "UNITED STATES", "Waltz named White House press secretary", "REPORTED", "Wire", "podium"),
]

ALSO = [
    (14, "Bolton: 6 months prison (4 Dec)", "REPORTED"),
    (15, "US jobs −6,000 Nov (4 Dec)", "REPORTED"),
    (16, "Tunisia migrants: 23 dead (4 Dec)", "REPORTED"),
    (17, "Hezbollah protest campaign", "REPORTED"),
    (18, "Artex hack claim; China denies", "CLAIM"),
    (19, "Kaniv dam hit, traffic closed", "CLAIM"),
    (20, "Farasan pier: limited damage", "REPORTED"),
    (21, "Araghchi at Doha, talks stall", "REPORTED"),
    (22, "950+ secured at Reko Diq", "REPORTED"),
    (23, "Pilot rescued by drone boat", "REPORTED"),
    (24, "Sarov radiation normal", "REPORTED"),
]

KPIS = [("26", "Fujian dead"), ("1.15M", "Gambia voters"), ("123", "drones overnight"),
        ("1961", "last US military\nexecution"), ("4", "killed Kyiv/Kaniv"),
        ("3rd", "night over Riyadh"), ("5 + ~30", "Reko Diq toll")]


def hero(draw, box, item):
    num, kicker, title, body, why, status, source, kind = item
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=CREAM, outline=LINE, width=1)
    if x1 - x0 > 500:  # wide band: scene on the left, text on the right
        scene(draw, (x0 + 8, y0 + 8, x0 + 348, y1 - 8), kind, num)
        badge(draw, x0 + 26, y0 + 26, num)
        tx, tw, y = x0 + 364, x1 - x0 - 380, y0 + 14
    else:
        sh = int((y1 - y0) * 0.45)
        scene(draw, (x0 + 8, y0 + 8, x1 - 8, y0 + sh), kind, num)
        badge(draw, x0 + 26, y0 + 26, num)
        tx, tw, y = x0 + 12, x1 - x0 - 24, y0 + sh + 12
    draw.text((tx, y), kicker, font=F(SANS_B, 11), fill=RED)
    y = put(draw, (tx, y + 16), title, F(SERIF_B, 21), width=tw, leading=24, max_lines=2)
    y = put(draw, (tx, y + 3), body, F(SANS, 13), width=tw, leading=16, max_lines=3)
    y = put(draw, (tx, y + 3), why, F(SANS_B, 12), fill=TEAL, width=tw, leading=15, max_lines=2)
    pill(draw, tx, y1 - 27, status, STATUS_BG[status])
    draw.text((x1 - 12, y1 - 24), source, font=F(SANS, 11), fill=GREY, anchor="ra")


def card(draw, box, item):
    num, kicker, title, status, source, kind = item
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 7, fill=CREAM, outline=LINE, width=1)
    scene(draw, (x0 + 6, y0 + 6, x1 - 6, y0 + 62), kind, num)
    badge(draw, x0 + 20, y0 + 20, num, r=13)
    draw.text((x0 + 9, y0 + 68), kicker, font=F(SANS_B, 9), fill=RED)
    put(draw, (x0 + 9, y0 + 81), title, F(SERIF_B, 14), width=x1 - x0 - 18, leading=16, max_lines=3)
    pill(draw, x0 + 9, y1 - 25, status, STATUS_BG[status])
    draw.text((x1 - 9, y1 - 22), source, font=F(SANS, 10), fill=GREY, anchor="ra")


def world_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, 8, fill=(196, 222, 228), outline=LINE)
    land = (122, 158, 118)
    w, h = x1 - x0, y1 - y0
    blobs = [
        [(0.04, 0.22), (0.20, 0.10), (0.30, 0.20), (0.26, 0.42), (0.16, 0.46), (0.06, 0.38)],
        [(0.20, 0.50), (0.30, 0.52), (0.28, 0.82), (0.21, 0.88), (0.17, 0.64)],
        [(0.44, 0.16), (0.56, 0.12), (0.58, 0.30), (0.48, 0.34), (0.43, 0.26)],
        [(0.45, 0.38), (0.58, 0.36), (0.60, 0.62), (0.52, 0.80), (0.46, 0.60)],
        [(0.58, 0.14), (0.86, 0.10), (0.92, 0.30), (0.78, 0.46), (0.64, 0.40), (0.58, 0.28)],
        [(0.78, 0.62), (0.92, 0.60), (0.94, 0.78), (0.80, 0.80)],
    ]
    for blob in blobs:
        draw.polygon([(x0 + px * w, y0 + py * h) for px, py in blob], fill=land)
    draw.text((x0 + 10, y0 + 7), "WHERE IT HAPPENED", font=F(SANS_B, 11), fill=NAVY)
    pins = {1: (0.43, 0.44), 2: (0.57, 0.24), 3: (0.17, 0.34), 4: (0.62, 0.40),
            5: (0.65, 0.38), 6: (0.83, 0.38), 7: (0.70, 0.36), 8: (0.24, 0.28),
            9: (0.55, 0.27), 10: (0.63, 0.42), 11: (0.66, 0.41), 12: (0.66, 0.20),
            13: (0.20, 0.30)}
    for num, (px, py) in pins.items():
        badge(draw, x0 + px * w, y0 + py * h, num, r=11)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Masthead (deep navy-teal) + red ticker
    d.rectangle([0, 0, W, 94], fill=NAVY)
    d.rectangle([0, 94, W, 116], fill=RED)
    d.text((18, 14), "THE DAILY LEDGER", font=F(SERIF_B, 40), fill=CREAM)
    d.text((20, 62), "24 stories · 13 pictured · every claim labelled", font=F(SANS_B, 13), fill=GOLD)
    d.text((1006, 16), "Saturday", font=F(SERIF_B, 30), fill=CREAM, anchor="ra")
    d.text((1006, 52), "5 December 2026", font=F(SERIF_B, 30), fill=GOLD, anchor="ra")
    d.text((18, 99), "BREAKING  ·  Gambia votes  ·  123 drones over Kyiv/Kaniv  ·  Fort Hood 1pm CST  ·  Bitcoin below $50k",
           font=F(SANS_B, 14), fill=(255, 255, 255))
    # KPI strip, shuffled order
    kx = 12
    for value, label in KPIS:
        kw = 140 if value != "5 + ~30" else 156
        d.rounded_rectangle([kx, 124, kx + kw, 172], 7, fill=(255, 255, 255), outline=LINE)
        d.text((kx + 10, 129), value, font=F(SERIF_B, 24), fill=NAVY)
        put(d, (kx + 10, 157), label.replace("\n", " "), F(SANS_B, 10), fill=GREY, width=kw - 16, leading=11, max_lines=1)
        kx += kw + 6
    # Heroes: one wide left, two stacked right of it; map+ALSO far right column
    hero(d, (12, 180, 332, 502), HEROES[0])
    hero(d, (340, 180, 660, 502), HEROES[1])
    world_map(d, (668, 180, 1012, 302))
    # ALSO dark panel
    d.rounded_rectangle([668, 310, 1012, 502], 8, fill=(24, 34, 46))
    d.text((682, 318), "ALSO TODAY", font=F(SANS_B, 14), fill=GOLD)
    d.text((998, 319), "source: wire", font=F(SANS, 11), fill=(190, 198, 208), anchor="ra")
    y = 340
    for num, text, status in ALSO:
        badge(d, 690, y + 6, num, r=8)
        put(d, (704, y), text, F(SANS_B, 11), fill=CREAM, width=232, leading=13, max_lines=1)
        d.text((998, y + 1), status, font=F(SANS_B, 9), fill=GOLD if status != "CLAIM" else (255, 130, 130), anchor="ra")
        y += 14
    # Third hero as wide band
    hero(d, (12, 510, 1012, 632), HEROES[2])
    # Ten small cards, 5 x 2
    for i, item in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = 12 + col * 202
        y = 640 + row * 168
        card(d, (x, y, x + 194, y + 160), item)
    # Footer: DATE CHECK two lines + legend
    d.rectangle([0, 980, W, H], fill=NAVY)
    d.text((16, 986), "DATE CHECK: Bolton, US jobs and Tunisia are 4 Dec finals — kept out of the leads.",
           font=F(SANS_B, 13), fill=CREAM)
    d.text((16, 1004), "Hormuz cause and Kaniv dam are CLAIM.  Legend: CONFIRMED = verified · REPORTED = attributed · CLAIM = disputed.",
           font=F(SANS, 12), fill=(205, 216, 226))
    img.save("entry.png")
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
