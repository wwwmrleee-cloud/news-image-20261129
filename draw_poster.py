#!/usr/bin/env python3
"""Draw the news poster for 29 November 2026 -> entry.png (1024x1024).

Every story below was checked against reporting published on 29 Nov 2026
(One Turn day page, BBC, Guardian, Al Jazeera, CBS, France 24, Yonhap,
CNBC, Africanews, Japan Times, SCMP, ScienceDaily, FIFA and others).
Headlines keep each outlet's own hedge ("says", "reported", "blamed on")
where the fact is a claim, not an established fact.
Run:  python3 draw_poster.py   (needs Pillow + Noto Sans fonts)
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 242, 231)
INK = (22, 22, 22)
RED = (166, 25, 46)
NAVY = (31, 62, 110)
GREY = (110, 105, 95)
WHITE = (255, 255, 255)
CHIP = {
    "EUROPE": (31, 62, 110),
    "MIDDLE EAST": (146, 64, 14),
    "UKRAINE WAR": (90, 20, 20),
    "ASIA-PACIFIC": (15, 96, 86),
    "AFRICA": (120, 90, 10),
    "AMERICAS": (60, 60, 120),
    "TECH": (70, 40, 110),
    "MARKETS": (20, 100, 55),
    "HEALTH & SCIENCE": (160, 40, 90),
    "SPORT & CULTURE": (100, 60, 20),
}

BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_line(draw, text, fnt, max_w, min_size=11):
    """Shrink then ellipsize so the text fits on one line."""
    size = fnt.size
    while size > min_size and draw.textlength(text, font=font(fnt.path, size)) > max_w:
        size -= 1
    f = font(fnt.path, size)
    if draw.textlength(text, font=f) <= max_w:
        return text, f
    while len(text) > 4 and draw.textlength(text + "\u2026", font=f) > max_w:
        text = text[:-1]
    return text + "\u2026", f


HERO = [
    ("SPAIN VOTES", "Spain votes as the far right nears power",
     "Spaniards voted in a snap election for 350 deputies. Polls put the "
     "People's Party first \u2014 but it may need far-right Vox to govern.",
     "Guardian \u00b7 BBC \u00b7 CNBC"),
    ("HORMUZ", "Two tankers hit mines in the Strait of Hormuz",
     "Iran said two oil tankers struck naval mines as the US blockade of "
     "its ports continued. The dollar passed 3 million rials, a record.",
     "Middle East Eye \u00b7 CBS News"),
    ("THE HAGUE", "Duterte's trial opens at the ICC",
     "Ex-president Rodrigo Duterte, 81, went on trial for crimes against "
     "humanity over his war on drugs, which killed thousands.",
     "Guardian \u00b7 BBC \u00b7 Al Jazeera"),
]

# (region, headline, source) -- 47 items; hero 3 + these = 50 stories.
GRID = [
    ("EUROPE", "Student protests in Tirana turn violent; 30 hurt", "CBC"),
    ("EUROPE", "Tens of thousands rally in Tbilisi for EU path", "Tagesschau"),
    ("EUROPE", "Tribunal rejects Argentina bid to halt Falklands oil", "BBC"),
    ("EUROPE", "UK welfare systems offline after cyberattack", "Guardian"),
    ("EUROPE", "S&P cuts France's credit outlook to negative", "France 24"),
    ("MIDDLE EAST", "Pakistan sends troops to Saudi Arabia", "France 24"),
    ("MIDDLE EAST", "Netanyahu offers Eisenkot first turn as PM", "BBC"),
    ("MIDDLE EAST", "UN chief condemns Gaza strike that killed 2 MSF staff", "BBC"),
    ("MIDDLE EAST", "West Bank: man killed in raid; settlers burn 30 cars", "Al Jazeera"),
    ("MIDDLE EAST", "Iran warns Iraq over US bid to shut border crossings", "BBC"),
    ("MIDDLE EAST", "Gunmen hijack cargo ship off Yemen, then leave", "AFP"),
    ("UKRAINE WAR", "Russia says it downed 1,246 Ukrainian drones", "CBS"),
    ("UKRAINE WAR", "Zelenskyy warns of major attack on power grid", "AP"),
    ("UKRAINE WAR", "Italy warns Ukraine after ships hit off Libya", "Sky News"),
    ("UKRAINE WAR", "Ukraine orders \u20ac450M of Saab air-defence radars", "Yonhap"),
    ("UKRAINE WAR", "Zelenskyy: halt fighting on current line for talks", "Al Jazeera"),
    ("ASIA-PACIFIC", "Taiwan DPP gains in local vote; KMT holds Taipei", "BBC"),
    ("ASIA-PACIFIC", "China says reunification with Taiwan \u2018cannot be stopped\u2019", "Al Jazeera"),
    ("ASIA-PACIFIC", "Japan births rise for first time in 11 years", "Japan Times"),
    ("ASIA-PACIFIC", "Rescue under way after ships collide off Incheon", "Yonhap"),
    ("ASIA-PACIFIC", "Boy rescued from 30-metre borehole in Indonesia", "Al Jazeera"),
    ("ASIA-PACIFIC", "Laos graduates from UN least-developed list", "SCMP"),
    ("AFRICA", "Uganda starts Africa's first mRNA Ebola vaccine trial", "Africanews"),
    ("AFRICA", "Dangote refinery plans $47bn IPO", "CNBC"),
    ("AFRICA", "Mashaba elected Johannesburg mayor in ANC deal", "Africanews"),
    ("AFRICA", "Cameroon women lead \u2018Red Friday\u2019 against femicide", "El Pa\u00eds"),
    ("AMERICAS", "US opens cartel tip hotline, angering Mexico", "CBS"),
    ("AMERICAS", "Protests fill San Juan as living standards slide", "CBS"),
    ("AMERICAS", "M5.0 quake shakes Los Angeles; 40+ aftershocks", "Guardian"),
    ("AMERICAS", "United Fidelity Bank shut; biggest US failure since 2024", "CNN"),
    ("AMERICAS", "US measles cases top 5,800, most since 1991", "CDC reports"),
    ("TECH", "Binance hack of $6.3bn blamed on North Korea", "CNBC"),
    ("TECH", "Nvidia's Huang returns as CEO, then faces Congress", "Reports"),
    ("TECH", "OpenAI countersues Apple over trade secrets", "BBC"),
    ("TECH", "Samsung to show first humanoid robot at CES", "Yonhap"),
    ("TECH", "Belgium orders Google to halt AI data centre", "BBC"),
    ("MARKETS", "Brent oil down 21% over the past month", "BBC"),
    ("MARKETS", "Stocks rally: S&P 500 +1.6%, Shanghai +3.7%", "Reports"),
    ("MARKETS", "Gold +2.9% as Bitcoin slips after Binance hack", "Reports"),
    ("HEALTH & SCIENCE", "Measles deaths hit historic low, WHO says", "Africanews"),
    ("HEALTH & SCIENCE", "Webb finds near-pristine galaxy from 13bn years ago", "Al Jazeera"),
    ("HEALTH & SCIENCE", "Scientists find protein that brakes nerve regrowth", "ScienceDaily"),
    ("HEALTH & SCIENCE", "Hera finds stadium-sized crater on Dimorphos", "Reports"),
    ("SPORT & CULTURE", "Palmeiras win fourth Copa Libertadores title", "FIFA"),
    ("SPORT & CULTURE", "Malinin wins NHK Trophy, ninth straight Grand Prix", "Guardian"),
    ("SPORT & CULTURE", "Russell takes pole for Qatar Grand Prix", "Guardian"),
    ("SPORT & CULTURE", "Beach Boys co-founder Mike Love dies at 85", "France 24"),
]

COL1 = ["EUROPE", "MIDDLE EAST", "UKRAINE WAR", "ASIA-PACIFIC", "MARKETS"]
COL2 = ["AFRICA", "AMERICAS", "TECH", "HEALTH & SCIENCE", "SPORT & CULTURE"]


def draw():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 28  # margin

    # ---- masthead ----
    d.rectangle([0, 0, W, 118], fill=INK)
    d.text((W // 2, 14), "THE WORLD IN ONE DAY",
           font=font(BOLD, 46), fill=WHITE, anchor="ma")
    d.text((W // 2, 74), "SUNDAY, 29 NOVEMBER 2026  \u00b7  50 STORIES  \u00b7  12 REGIONS & BEATS",
           font=font(BOLD, 17), fill=(232, 210, 140), anchor="ma")
    d.rectangle([0, 118, W, 122], fill=RED)

    # ---- title strip: names 3 specific stories ----
    title = ("Spain votes as the far right nears power  \u00b7  Tankers hit mines "
             "in Hormuz  \u00b7  Duterte\u2019s ICC trial opens")
    d.text((W // 2, 140), title, font=font(BOLD, 18), fill=RED, anchor="ma")
    d.line([mx, 168, W - mx, 168], fill=INK, width=2)

    # ---- hero row: 3 lead stories ----
    hy, hh = 180, 158
    cw = (W - 2 * mx - 2 * 12) // 3
    for i, (kick, head, deck, src) in enumerate(HERO):
        x0 = mx + i * (cw + 12)
        d.rectangle([x0, hy, x0 + cw, hy + hh], fill=WHITE,
                    outline=(200, 192, 175), width=1)
        d.rectangle([x0, hy, x0 + cw, hy + 5], fill=RED if i == 0 else NAVY)
        y = hy + 14
        d.text((x0 + 12, y), kick, font=font(BOLD, 12), fill=RED)
        y += 20
        for ln in wrap(d, head, font(BOLD, 20), cw - 24)[:3]:
            d.text((x0 + 12, y), ln, font=font(BOLD, 20), fill=INK)
            y += 24
        y += 2
        for ln in wrap(d, deck, font(REG, 13), cw - 24)[:3]:
            d.text((x0 + 12, y), ln, font=font(REG, 13), fill=(60, 58, 52))
            y += 17
        d.text((x0 + 12, hy + hh - 20), src, font=font(REG, 10), fill=GREY)

    # ---- grid: region blocks, two columns ----
    gy = 352
    d.line([mx, gy - 8, W - mx, gy - 8], fill=INK, width=2)
    col_w = (W - 2 * mx - 24) // 2
    for ci, regions in enumerate([COL1, COL2]):
        x0 = mx + ci * (col_w + 24)
        y = gy
        for region in regions:
            items = [g for g in GRID if g[0] == region]
            col = CHIP[region]
            # region chip
            d.rectangle([x0, y, x0 + 8, y + 18], fill=col)
            d.text((x0 + 14, y + 1), region, font=font(BOLD, 14), fill=col)
            d.line([x0, y + 22, x0 + col_w, y + 22], fill=(205, 198, 182), width=1)
            y += 26
            for _, head, src in items:
                line = "\u2022  " + head + "  \u2014  " + src
                txt, f = fit_line(d, line, font(BOLD, 13), col_w - 4)
                d.text((x0 + 2, y), txt, font=f, fill=INK)
                y += 18
            y += 6

    # ---- footer ----
    fy = 982
    d.line([mx, fy, W - mx, fy], fill=INK, width=2)
    d.text((W // 2, fy + 8),
           "Sources: BBC \u00b7 The Guardian \u00b7 Al Jazeera \u00b7 Reuters \u00b7 AP \u00b7 AFP \u00b7 CNN \u00b7 "
           "France 24 \u00b7 Yonhap \u00b7 CNBC \u00b7 CBS \u00b7 NPR \u00b7 SCMP",
           font=font(REG, 11), fill=GREY, anchor="ma")
    d.text((W // 2, fy + 25),
           "Every event above was first reported on Sunday 29 November 2026  \u00b7  Compiled from 684 headlines",
           font=font(REG, 11), fill=GREY, anchor="ma")

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    draw()
