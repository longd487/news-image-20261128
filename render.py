#!/usr/bin/env python3
"""Render entry.png for news-image-20261128: six verified stories from
Saturday 28 November 2026, one 1024x1024 front-page image.

Written from scratch in this session. Layout is my own design:
navy masthead + date, six story rows (icon chip, tag, headline, detail),
navy footer with sources. Deterministic: same input always yields the
same PNG bytes (fixed fonts, no timestamps, no randomness).
"""
import hashlib
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 247)
INK = (24, 24, 24)
NAVY = (16, 35, 63)
GOLD = (201, 162, 39)
HAIRLINE = (216, 210, 196)
MUTED = (110, 108, 100)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_BOLD = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")
SANS_BOLD = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# (tag, colour, headline, detail, icon-kind)
STORIES = [
    (
        "FINANCE · USA",
        (31, 78, 121),
        "Biggest US bank failure in two years",
        "Regulators shut Indiana's United Fidelity Bank; the FDIC puts the "
        "cost at $1.83bn as First Citizens takes over. — FDIC, Reuters",
        "bank",
    ),
    (
        "ELECTION · TAIWAN",
        (14, 124, 107),
        "Taiwan votes nuclear power back",
        "Voters pass a referendum to end the nuclear-free policy, 7.43m to "
        "4.56m; KMT takes 11 of 22 mayoral posts, DPP 10. — CEC",
        "ballot",
    ),
    (
        "TRAGEDY · AFGHANISTAN",
        (176, 42, 48),
        "Blast at Afghan school kills 10",
        "An explosives depot beside a school in Kunar blows up at 10 a.m.; "
        "110 hurt, most of them children. Officials blame negligence. — AP, CNN",
        "blast",
    ),
    (
        "WAR · SAUDI ARABIA",
        (107, 63, 160),
        "Houthi missile at Riyadh shot down",
        "Saudi defences intercept a cruise missile aimed at the capital "
        "overnight; Houthis also claim strikes on an airport and energy sites. "
        "— Reuters",
        "missile",
    ),
    (
        "WAR · UKRAINE",
        (74, 85, 104),
        "Record drone night, Black Sea truce offer",
        "Russia says it downed 1,246 Ukrainian drones; Kyiv hits Russian oil "
        "sites and offers a Black Sea ceasefire. Moscow has yet to reply. "
        "— RFE/RL",
        "drone",
    ),
    (
        "ELECTION · AUSTRALIA",
        (46, 125, 50),
        "Victoria landslide ends 12 years of Labor",
        "The Liberal–National Coalition sweeps the state vote; Jess Wilson, "
        "36, becomes premier as the premier loses his own seat. — ABC",
        "parliament",
    ),
]

MASTHEAD_H = 104
ROW_H = 148
FOOTER_H = 32
ROWS_TOP = MASTHEAD_H
ROWS_BOTTOM = ROWS_TOP + 6 * ROW_H  # 992
assert ROWS_BOTTOM + FOOTER_H == H


def draw_tracked(draw, xy, text, fnt, fill, tracking=3):
    """Draw text with extra tracking between characters."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x


def rounded_square(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def icon_bank(d, x0, y0, s, fg):
    # pediment + three columns + base, white on colour
    d.polygon([(x0 + 8, y0 + 26), (x0 + s - 8, y0 + 26),
               (x0 + s / 2, y0 + 10)], fill=fg)
    d.rectangle([x0 + 8, y0 + 30, x0 + s - 8, y0 + 34], fill=fg)
    for cx in (x0 + 18, x0 + s / 2 - 4, x0 + s - 26):
        d.rectangle([cx, y0 + 38, cx + 8, y0 + 62], fill=fg)
    d.rectangle([x0 + 8, y0 + 66, x0 + s - 8, y0 + 72], fill=fg)


def icon_ballot(d, x0, y0, s, fg):
    # ballot box with a check mark
    d.rounded_rectangle([x0 + 12, y0 + 28, x0 + s - 12, y0 + 72],
                        radius=4, outline=fg, width=5)
    d.rectangle([x0 + 26, y0 + 20, x0 + s - 26, y0 + 28], fill=fg)
    d.line([(x0 + 22, y0 + 52), (x0 + 36, y0 + 64), (x0 + 62, y0 + 34)],
           fill=fg, width=7, joint="curve")


def icon_blast(d, x0, y0, s, fg):
    # starburst: 12 alternating-radius points around the centre
    import math
    cx, cy = x0 + s / 2, y0 + s / 2
    pts = []
    for i in range(24):
        ang = math.pi * i / 12
        r = 34 if i % 2 == 0 else 16
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=fg)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=NAVY)


def icon_missile(d, x0, y0, s, fg):
    # diagonal rocket: nose, body, fins, flame
    d.polygon([(x0 + 62, y0 + 14), (x0 + 74, y0 + 26), (x0 + 44, y0 + 56),
               (x0 + 32, y0 + 44)], fill=fg)
    d.polygon([(x0 + 32, y0 + 44), (x0 + 44, y0 + 56), (x0 + 30, y0 + 62),
               (x0 + 24, y0 + 50)], fill=fg)
    d.polygon([(x0 + 44, y0 + 56), (x0 + 56, y0 + 68), (x0 + 50, y0 + 74),
               (x0 + 38, y0 + 62)], fill=fg)
    d.polygon([(x0 + 24, y0 + 62), (x0 + 30, y0 + 68), (x0 + 18, y0 + 76)],
              fill=GOLD)


def icon_drone(d, x0, y0, s, fg):
    # quadcopter: body + four arms + four rotors
    cx, cy = x0 + s / 2, y0 + s / 2
    for ax, ay in ((x0 + 16, y0 + 16), (x0 + s - 16, y0 + 16),
                   (x0 + 16, y0 + s - 16), (x0 + s - 16, y0 + s - 16)):
        d.line([(cx, cy), (ax, ay)], fill=fg, width=4)
        d.ellipse([ax - 9, ay - 9, ax + 9, ay + 9], outline=fg, width=4)
    d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=fg)


def icon_parliament(d, x0, y0, s, fg):
    # domed building: dome + columns + base
    d.pieslice([x0 + 24, y0 + 10, x0 + s - 24, y0 + 46], 180, 360, fill=fg)
    d.rectangle([x0 + 40, y0 + 8, x0 + s - 40, y0 + 14], fill=fg)
    for cx in (x0 + 20, x0 + s / 2 - 4, x0 + s - 28):
        d.rectangle([cx, y0 + 32, cx + 8, y0 + 60], fill=fg)
    d.rectangle([x0 + 12, y0 + 64, x0 + s - 12, y0 + 72], fill=fg)


ICONS = {
    "bank": icon_bank,
    "ballot": icon_ballot,
    "blast": icon_blast,
    "missile": icon_missile,
    "drone": icon_drone,
    "parliament": icon_parliament,
}


def wrap_text(draw, text, fnt, max_width):
    """Greedy word wrap by measured width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ------------------------------------------------------
    d.rectangle([0, 0, W, MASTHEAD_H], fill=NAVY)
    f_small = font(SANS_BOLD, 19)
    f_date = font(SERIF_BOLD, 40)
    draw_tracked(d, (28, 16), "THE WORLD IN ONE IMAGE", f_small, GOLD, 4)
    d.text((28, 44), "SATURDAY, 28 NOVEMBER 2026", font=f_date, fill=(255, 255, 255))
    # small globe glyph, right side of masthead
    gx, gy, gr = 940, 52, 30
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(255, 255, 255), width=3)
    d.ellipse([gx - 12, gy - gr, gx + 12, gy + gr], outline=(255, 255, 255), width=2)
    d.line([(gx - gr, gy), (gx + gr, gy)], fill=(255, 255, 255), width=2)
    d.line([(gx - 24, gy - 18), (gx + 24, gy - 18)], fill=(255, 255, 255), width=2)
    d.line([(gx - 24, gy + 18), (gx + 24, gy + 18)], fill=(255, 255, 255), width=2)

    # --- story rows ----------------------------------------------------
    f_tag = font(SANS_BOLD, 17)
    f_head = font(SANS_BOLD, 29)
    f_body = font(SANS, 20)
    text_x = 132
    text_w = 1000 - text_x
    for i, (tag, colour, headline, detail, kind) in enumerate(STORIES):
        y0 = ROWS_TOP + i * ROW_H
        if i:
            d.line([(28, y0), (996, y0)], fill=HAIRLINE, width=2)
        # icon chip
        rounded_square(d, [24, y0 + 30, 24 + 88, y0 + 30 + 88], 12, colour)
        ICONS[kind](d, 24, y0 + 30, 88, (255, 255, 255))
        # tag
        d.text((text_x, y0 + 14), tag, font=f_tag, fill=colour)
        # headline: must fit one line
        assert d.textlength(headline, font=f_head) <= text_w, headline
        d.text((text_x, y0 + 38), headline, font=f_head, fill=INK)
        # detail: at most two lines
        lines = wrap_text(d, detail, f_body, text_w)
        assert len(lines) <= 2, (headline, lines)
        for j, line in enumerate(lines):
            d.text((text_x, y0 + 78 + j * 26), line, font=f_body, fill=(58, 58, 58))

    # --- footer --------------------------------------------------------
    d.rectangle([0, ROWS_BOTTOM, W, H], fill=NAVY)
    f_foot = font(SANS, 16)
    foot = "Sources: FDIC · Reuters · AP · CNN · ABC · RFE/RL · CEC — 28 November 2026"
    fw = d.textlength(foot, font=f_foot)
    d.text(((W - fw) / 2, ROWS_BOTTOM + 6), foot, font=f_foot, fill=(255, 255, 255))

    return img


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    out = os.path.join(here, "entry.png")
    img = render()
    img.save(out, format="PNG")
    data = open(out, "rb").read()
    assert len(data) <= 1048576, len(data)
    assert img.size == (1024, 1024)
    print("entry.png", len(data), "bytes, sha256",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
