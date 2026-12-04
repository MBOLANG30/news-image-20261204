#!/usr/bin/env python3
"""Draw the front page for Friday 4 December 2026's world news.

A newspaper front page, drawn programmatically with Pillow: masthead with
the date big and prominent, eight news panels (one per verified story of
the day, first reported 4 Dec 2026 in some time zone), a footer ticker of
the day's other stories, and a sources line. Deterministic: same input,
same bytes, every run. No network, no fonts outside the system DejaVu set.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (248, 244, 236)
NAVY = (20, 33, 61)
NAVY_LIGHT = (31, 48, 84)
GOLD = (212, 175, 55)
INK = (24, 24, 24)
GREY = (74, 74, 74)
CARD = (255, 255, 255)
RULE = (203, 196, 182)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"


def wrap(draw, text, fnt, width):
    """Greedy word wrap of `text` to pixel `width`; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def fit_lines(draw, text, fnt, width, max_lines, min_size, name):
    """Wrap `text`; shrink the font until it fits `max_lines`, min `min_size`."""
    size = fnt.size
    while size > min_size:
        f = font(name, size)
        if len(wrap(draw, text, f, width)) <= max_lines:
            return f, wrap(draw, text, f, width)
        size -= 1
    f = font(name, min_size)
    return f, wrap(draw, text, f, width)[:max_lines]


# ---------------------------------------------------------------- motifs
def motif_chip(d, x, y, s, c):
    d.rectangle([x + s * 0.22, y + s * 0.22, x + s * 0.78, y + s * 0.78],
                fill=c, outline=NAVY, width=3)
    d.rectangle([x + s * 0.4, y + s * 0.4, x + s * 0.6, y + s * 0.6],
                fill=(255, 255, 255), outline=NAVY, width=2)
    for i in range(3):
        t = 0.32 + i * 0.18
        d.line([(x + s * t, y + s * 0.05), (x + s * t, y + s * 0.22)],
               fill=NAVY, width=4)
        d.line([(x + s * t, y + s * 0.78), (x + s * t, y + s * 0.95)],
               fill=NAVY, width=4)
        d.line([(x + s * 0.05, y + s * t), (x + s * 0.22, y + s * t)],
               fill=NAVY, width=4)
        d.line([(x + s * 0.78, y + s * t), (x + s * 0.95, y + s * t)],
               fill=NAVY, width=4)


def motif_blast(d, x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    outer, inner = [], []
    for k in range(16):
        a = 2 * math.pi * k / 16
        r = s * 0.46 if k % 2 == 0 else s * 0.2
        outer.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(outer, fill=c, outline=NAVY)
    d.ellipse([cx - s * 0.13, cy - s * 0.13, cx + s * 0.13, cy + s * 0.13],
              fill=(255, 255, 255), outline=NAVY, width=2)


def motif_chart(d, x, y, s, c):
    d.line([(x + s * 0.1, y + s * 0.15), (x + s * 0.1, y + s * 0.9),
            (x + s * 0.9, y + s * 0.9)], fill=NAVY, width=4)
    pts = [(x + s * 0.14, y + s * 0.3), (x + s * 0.34, y + s * 0.42),
           (x + s * 0.52, y + s * 0.38), (x + s * 0.7, y + s * 0.62),
           (x + s * 0.86, y + s * 0.82)]
    d.line(pts, fill=c, width=6, joint="curve")
    d.polygon([(x + s * 0.86, y + s * 0.82), (x + s * 0.72, y + s * 0.8),
               (x + s * 0.86, y + s * 0.66)], fill=c)


def motif_wave(d, x, y, s, c):
    for j, yy in enumerate((0.3, 0.52, 0.74)):
        pts = []
        for k in range(25):
            t = k / 24
            pts.append((x + s * t,
                        y + s * yy + s * 0.07 * math.sin(2 * math.pi * t * 2)))
        d.line(pts, fill=c if j != 1 else NAVY, width=6, joint="curve")


def motif_ballot(d, x, y, s, c):
    d.rounded_rectangle([x + s * 0.08, y + s * 0.42, x + s * 0.92, y + s * 0.95],
                        radius=6, fill=c, outline=NAVY, width=3)
    d.rectangle([x + s * 0.08, y + s * 0.34, x + s * 0.92, y + s * 0.48],
                fill=NAVY)
    d.polygon([(x + s * 0.3, y + s * 0.02), (x + s * 0.62, y + s * 0.02),
               (x + s * 0.56, y + s * 0.4), (x + s * 0.24, y + s * 0.4)],
              fill=(255, 255, 255), outline=NAVY)
    d.line([(x + s * 0.28, y + s * 0.7), (x + s * 0.44, y + s * 0.86),
            (x + s * 0.74, y + s * 0.56)], fill=(255, 255, 255), width=6)


def motif_flag(d, x, y, s, c):
    d.line([(x + s * 0.18, y + s * 0.05), (x + s * 0.18, y + s * 0.95)],
           fill=NAVY, width=5)
    d.polygon([(x + s * 0.18, y + s * 0.08), (x + s * 0.9, y + s * 0.08),
               (x + s * 0.9, y + s * 0.5), (x + s * 0.18, y + s * 0.5)],
              fill=c, outline=NAVY)
    d.ellipse([x + s * 0.3, y + s * 0.18, x + s * 0.48, y + s * 0.36],
              fill=(255, 255, 255))


def motif_lock(d, x, y, s, c):
    d.arc([x + s * 0.28, y + s * 0.08, x + s * 0.72, y + s * 0.55],
          start=180, end=0, fill=NAVY, width=7)
    d.rounded_rectangle([x + s * 0.14, y + s * 0.48, x + s * 0.86, y + s * 0.94],
                        radius=8, fill=c, outline=NAVY, width=3)
    d.ellipse([x + s * 0.44, y + s * 0.6, x + s * 0.56, y + s * 0.72],
              fill=(255, 255, 255))
    d.line([(x + s * 0.5, y + s * 0.7), (x + s * 0.5, y + s * 0.84)],
           fill=(255, 255, 255), width=4)


def motif_sun(d, x, y, s, c):
    cx, cy = x + s / 2, y + s / 2
    for k in range(8):
        a = 2 * math.pi * k / 8
        d.line([(cx + s * 0.3 * math.cos(a), cy + s * 0.3 * math.sin(a)),
                (cx + s * 0.46 * math.cos(a), cy + s * 0.46 * math.sin(a))],
               fill=c, width=5)
    d.ellipse([cx - s * 0.22, cy - s * 0.22, cx + s * 0.22, cy + s * 0.22],
              fill=c, outline=NAVY, width=3)


MOTIFS = {
    "chip": motif_chip,
    "blast": motif_blast,
    "chart": motif_chart,
    "wave": motif_wave,
    "ballot": motif_ballot,
    "flag": motif_flag,
    "lock": motif_lock,
    "sun": motif_sun,
}

PANELS = [
    ("USA \u00b7 SENATE", "Nvidia chief grilled over China chips",
     ["Huang admits AI chips likely smuggled to China",
      "Senators subpoena Lutnick over export controls"],
     (185, 28, 28), "chip"),
    ("UKRAINE \u00b7 WAR", "Russian strike hits Kyiv mall, 5 killed",
     ["Aerial attacks hit mall and other sites",
      "Five civilians dead, officials say"],
     (29, 78, 216), "blast"),
    ("MARKETS \u00b7 CRYPTO", "Bitcoin dives below $52,000",
     ["Down nearly 14% in a day; crypto market",
      "value falls under $2 trillion"],
     (15, 118, 110), "chart"),
    ("NEPAL \u00b7 FLOODS", "Nepal flood toll jumps to 5,366",
     ["3,915 missing from August floods declared dead",
      "Death certificates now issued to families"],
     (124, 58, 237), "wave"),
    ("ISRAEL \u00b7 POLITICS", "Eisenkot coalition hinges on two rabbis",
     ["Both ultra-Orthodox rabbis in their 90s",
      "Sunday deadline to form a new government"],
     (180, 83, 9), "ballot"),
    ("GAZA \u00b7 US TROOPS", "500 US troops could deploy to Gaza",
     ["US general: deployment possible within 60 days",
      "Part of stabilisation force planning"],
     (159, 18, 57), "flag"),
    ("TECH \u00b7 SECURITY", "Tech giants back encryption upgrade",
     ["OpenAI, Anthropic, Google back US call",
      "AI fears mount over digital security"],
     (31, 120, 110), "lock"),
    ("CLIMATE \u00b7 EL NI\u00d1O", "Strongest El Ni\u00f1o on record to peak",
     ["UN: record event peaks December\u2013January",
      "Wild weather ahead across the globe"],
     (217, 130, 30), "sun"),
]

TICKER = ("ALSO TODAY \u2014 EXECUTION: Army readies firing squad for Fort "
          "Hood gunman; final court appeal \u00b7 WHITE HOUSE: Trump lights "
          "National Christmas Tree \u00b7 CHINA: Draft rules to stop people "
          "falling in love with robots \u00b7 JOBS: US jobless claims at "
          "57\u00bd-year low")


def draw_panel(d, x, y, w, h, kicker, headline, subs, accent, motif):
    d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=CARD,
                        outline=RULE, width=2)
    d.rectangle([x + 2, y + 8, x + 10, y + h - 8], fill=accent)
    tx = x + 22
    text_w = w - 22 - 104  # leave room for the motif at top right
    kf = font(SANS_B, 15)
    d.text((tx, y + 10), kicker, font=kf, fill=accent)
    hf, hlines = fit_lines(d, headline, font(SANS_B, 27), text_w, 2, 22, SANS_B)
    hy = y + 34
    for line in hlines:
        d.text((tx, hy), line, font=hf, fill=INK)
        hy += hf.size + 5
    sy = y + 34 + 2 * (27 + 5) + 6
    sf = font(SANS, 17)
    for sub in subs:
        for line in wrap(d, sub, sf, w - 44):
            d.text((tx, sy), line, font=sf, fill=GREY)
            sy += 21
    MOTIFS[motif](d, x + w - 98, y + 10, 86, accent)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Outer frame.
    d.rectangle([6, 6, W - 7, H - 7], outline=NAVY, width=4)
    # Masthead.
    d.rectangle([12, 12, W - 13, 150], fill=NAVY)
    tf = font(SERIF_B, 50)
    title = "THE WORLD IN ONE PICTURE"
    d.text(((W - d.textlength(title, font=tf)) / 2, 22), title,
           font=tf, fill=(255, 255, 255))
    df = font(SANS_B, 36)
    date = "FRIDAY 4 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=df)) / 2, 80), date,
           font=df, fill=GOLD)
    sf = font(SANS, 17)
    tag = "The day\u2019s world news \u2014 in one image"
    d.text(((W - d.textlength(tag, font=sf)) / 2, 124), tag,
           font=sf, fill=(200, 205, 220))
    # Panels: 2 columns x 4 rows.
    px, py, pw, ph, gap = 12, 158, 496, 168, 8
    for i, (kicker, headline, subs, accent, motif) in enumerate(PANELS):
        col, row = i % 2, i // 2
        draw_panel(d, px + col * (pw + gap), py + row * (ph + gap),
                   pw, ph, kicker, headline, subs, accent, motif)
    # Footer ticker.
    d.rectangle([12, 860, W - 13, 940], fill=NAVY_LIGHT)
    tf2 = font(SANS, 18)
    tlines = wrap(d, TICKER, tf2, W - 48)
    ty = 868
    for line in tlines[:3]:
        d.text((24, ty), line, font=tf2, fill=(235, 238, 245))
        ty += 23
    # Sources line.
    sf2 = font(SANS, 15)
    src = ("Sources: AP \u00b7 Reuters \u00b7 BBC \u2014 the day\u2019s news, "
           "4 December 2026")
    d.text(((W - d.textlength(src, font=sf2)) / 2, 952), src,
           font=sf2, fill=GREY)
    img.save(OUT, format="PNG", optimize=True)
    print(f"wrote {OUT} {os.path.getsize(OUT)} bytes")


if __name__ == "__main__":
    main()
