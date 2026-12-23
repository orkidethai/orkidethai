#!/usr/bin/env python3
"""Build the Christmas closing poster in three versions:
  julstangt-a4.pdf           A4 in colour
  julstangt-a4-svartvit.pdf  A4 in black line art: little ink, any printer
  julstangt-facebook.png     4:5 in colour, 1080 x 1350

Usage: python3 _print/julstangt-2026/build.py   (needs google-chrome)

Everything is drawn as vectors in millimetres, so it prints sharp at any
size. The spruce is generated here; the orchid is the website's own icon.
Next year: copy this folder, change the texts below and rebuild.
"""
import math
import random
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
ORCHID = (ROOT / "svg/orchid.svg").as_uri()
FONTS = (HERE.parent / "fonts").as_uri()

GREETING = ["God Jul", "& Gott Nytt År"]
CLOSED = "Julstängt"
DATES = "24 december - 4 januari"
REOPENS = "Vi öppnar igen tisdag 5 januari kl. 16.00"
THANKS = "Tack för i år!"

W = 210
PURPLE, INK = "#732a6e", "#2e1430"
GREENS = ["#1f4a35", "#2b6045", "#3b7553", "#4c8762"]


def curve(p0, p1, p2, t):
    """Point and direction (radians) at t on a quadratic Bezier curve."""
    x, y = ((1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c
            for a, b, c in zip(p0, p1, p2))
    dx, dy = (2 * (1 - t) * (b - a) + 2 * t * (c - b)
              for a, b, c in zip(p0, p1, p2))
    return x, y, math.atan2(dy, dx)


def twig(rng, x, y, angle, length, needle=6.5):
    """One spruce twig: a slightly bent stem with needles that shorten
    towards the tip."""
    bend = rng.uniform(-0.25, 0.25)
    p0 = (x, y)
    p1 = (x + math.cos(angle) * length / 2, y + math.sin(angle) * length / 2)
    p2 = (x + math.cos(angle + bend) * length, y + math.sin(angle + bend) * length)
    out = [f'<path d="M{p0[0]:.2f} {p0[1]:.2f}Q{p1[0]:.2f} {p1[1]:.2f} '
           f'{p2[0]:.2f} {p2[1]:.2f}" stroke="#5b4636" stroke-width=".7"/>']
    steps = int(length / 0.62)
    for i in range(steps + 1):
        t = i / steps
        nx, ny, d = curve(p0, p1, p2, t)
        size = needle * (1 - 0.6 * t ** 2) * rng.uniform(0.82, 1.08)
        spread = 0.85 - 0.45 * t
        for side in (-1, 1):
            a = d + side * (spread + rng.uniform(-0.1, 0.1))
            out.append(
                f'<path d="M{nx:.2f} {ny:.2f}l{math.cos(a) * size:.2f} '
                f'{math.sin(a) * size:.2f}" stroke="{rng.choice(GREENS)}" '
                f'stroke-width=".5"/>')
    return "".join(out)


def half_garland(rng, drop):
    """Right half of a garland, centred on x=0: along the top edge, then
    hanging `drop` mm down the side. Mirrored to make the left half."""
    out = []
    # Hanging side first, so the top part lies over it
    for i in range(n := max(2, round(drop / 13))):
        t = (n - 1 - i) / n
        y = 22 + drop * t
        x = 88 - 2 * math.sin(t * 3)
        out.append(twig(rng, x, y, math.pi / 2 + rng.uniform(-.12, .12), 23))
        for s in (-1, 1):
            out.append(twig(rng, x, y, math.pi / 2 + s * rng.uniform(.4, .6),
                            16 - 5 * t, 5.2))
    for i in range(8):
        x = 80 - i * 10.5
        y = 21 + 7 * math.sin((x / 88) * math.pi)
        # The outermost twig is short: printers clip the last 5 mm or so
        out.append(twig(rng, x, y, rng.uniform(-.08, .12), 22 if i else 12))
        out.append(twig(rng, x, y, -rng.uniform(.4, .6), 14, 5.2))
        out.append(twig(rng, x, y, rng.uniform(.5, .8), 18, 5.8))
    return "".join(out)


def berries(spots):
    return "".join(
        f'<circle cx="{x + dx}" cy="{y + dy}" r="{r}" fill="#c3272f"/>'
        f'<circle cx="{x + dx - .6}" cy="{y + dy - .7}" r=".5" fill="#fff" opacity=".75"/>'
        for x, y in spots
        for dx, dy, r in ((0, 0, 2), (3.6, 1.3, 1.7), (1.3, 3.7, 1.8)))


def orchid(x, y, width, turn=0):
    h = width * 253.34 / 288.97
    return (f'<image href="{ORCHID}" x="{x - width / 2}" y="{y - h / 2}" '
            f'width="{width}" height="{h}" transform="rotate({turn} {x} {y})"/>')


def garland(seed, drop, flowers, spots):
    rng = random.Random(seed)
    return ('<g fill="none" stroke-linecap="round">'
            f'<g transform="translate(105 0)">{half_garland(rng, drop)}</g>'
            f'<g transform="translate(105 0) scale(-1 1)">{half_garland(rng, drop)}</g>'
            f'</g>{berries(spots)}{"".join(orchid(*f) for f in flowers)}')


def line_orchid(x, y, width, turn=0):
    """The orchid as outlines, for the black and white version. Drawn in a
    box about 100 wide around (0, 0); white fills hide what lies behind."""
    sepal = "M0 4C-20 -14 -19 -42 0 -52C19 -42 20 -14 0 4Z"
    petal = ("M3 2C10 -26 30 -38 43 -30C55 -22 54 4 43 16C31 27 12 20 3 2Z")
    veins = "M12 -3Q24 -13 38 -19M13 0Q28 -5 44 -5M12 4Q26 7 38 7"
    lip = ("M0 2C-9 3 -15 10 -13 18C-9 17 -7 20 -5 25Q0 31 5 25"
           "C7 20 9 17 13 18C15 10 9 3 0 2Z")
    return (f'<g transform="translate({x} {y}) rotate({turn}) scale({width / 100})" '
            f'fill="#fff" stroke="#000" stroke-width="1.5" stroke-linejoin="round" '
            f'stroke-linecap="round"><path d="{sepal}" transform="rotate(142)"/>'
            f'<path d="{sepal}" transform="rotate(-142)"/><path d="{sepal}"/>'
            f'<path d="M0 -12V-42M-5 -14Q-8 -26 -6 -36M5 -14Q8 -26 6 -36" fill="none"/>'
            f'<path d="{petal}"/><path d="{veins}" fill="none"/>'
            f'<g transform="scale(-1 1)"><path d="{petal}"/>'
            f'<path d="{veins}" fill="none"/></g>'
            f'<path d="{lip}"/><path d="M0 12V22" fill="none"/>'
            f'<circle cy="4" r="4.5"/></g>')


def line_twig(x, y, angle, length, bend, needle=8):
    """An open spruce twig in thin black lines, curving `bend` radians."""
    p0 = (x, y)
    p1 = (x + math.cos(angle) * length / 2, y + math.sin(angle) * length / 2)
    p2 = (p1[0] + math.cos(angle + bend) * length / 2,
          p1[1] + math.sin(angle + bend) * length / 2)
    out = [f'<path d="M{p0[0]:.2f} {p0[1]:.2f}Q{p1[0]:.2f} {p1[1]:.2f} '
           f'{p2[0]:.2f} {p2[1]:.2f}"/>']
    steps = int(length / 1.9)
    for i in range(1, steps + 1):
        t = i / steps
        nx, ny, d = curve(p0, p1, p2, t)
        size = needle * (1 - 0.55 * t ** 2)
        for side in (-1, 1):
            a = d + side * (0.8 - 0.45 * t)
            out.append(f'<path d="M{nx:.2f} {ny:.2f}'
                       f'l{math.cos(a) * size:.2f} {math.sin(a) * size:.2f}"/>')
    return "".join(out)


def line_spray(y, reach, start):
    """Curved twigs to both sides of the page middle at `y`, `start` mm out
    so they do not tangle behind the flowers."""
    half = "".join(line_twig(*t) for t in [
        (start, 0, .3, reach, -.75),
        (start - 4, -5, -.5, reach * .6, .5),
        (start - 4, 7, .75, reach * .5, -.5)])
    return (f'<g fill="none" stroke="#000" stroke-width=".45" stroke-linecap="round">'
            f'<g transform="translate(105 {y})">{half}</g>'
            f'<g transform="translate(105 {y}) scale(-1 1)">{half}</g></g>')


def text(y, size, content, font="Figtree", weight=400, fill=INK, extra=""):
    return (f'<text x="105" y="{y}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" {extra}>{content}</text>')


def colour_art(h, drops):
    """Garlands for a page `h` mm high, hanging `drops` mm down the sides."""
    top = garland(4, drops[0],
                  [(78, 33, 31, -16), (132, 33, 31, 16), (105, 33, 42),
                   (18, 27, 23, -14), (192, 27, 23, 14)],
                  [(50, 27), (156, 27)])
    # The bottom garland is a quieter one, turned upside down
    bottom = garland(9, drops[1], [], [])
    flowers = "".join(orchid(*f) for f in
                      [(18, h - 26, 23, -14), (192, h - 26, 23, 14),
                       (105, h - 26, 29)])
    spots = berries([(60, h - 28), (147, h - 28)])
    return (f'{top}<g transform="translate(0 {h}) scale(1 -1)">{bottom}</g>'
            f'{spots}{flowers}')


def line_art():
    """Black line art for A4."""
    return (line_spray(40, 48, 36) + line_orchid(80, 42, 30, -16)
            + line_orchid(130, 42, 30, 16) + line_orchid(105, 40, 40)
            + line_spray(258, 40, 9) + line_orchid(105, 258, 25))


def poster(h, y, art, accent=PURPLE, ink=INK):
    """`h` is the page height; `y` holds the text baselines."""
    caps = 'letter-spacing="1.6"'
    return f"""<!DOCTYPE html><html lang="sv"><meta charset="utf-8">
<title>Julstängt - Orkide Thai Restaurang</title><style>
@font-face{{font-family:Charm;font-weight:400;src:url({FONTS}/Charm-Regular.ttf)}}
@font-face{{font-family:Charm;font-weight:700;src:url({FONTS}/Charm-Bold.ttf)}}
@font-face{{font-family:Figtree;font-weight:300 900;src:url({FONTS}/Figtree.ttf)}}
@page{{size:{W}mm {h}mm;margin:0}}
html,body{{margin:0;background:#fff}}
svg{{display:block;width:{W}mm;height:{h}mm}}
@media screen{{svg{{width:100vw;height:100vh}}}}
</style><svg viewBox="0 0 {W} {h}" text-anchor="middle">
{art}
{text(y[0], 15, "Orkide Thai Restaurang", "Charm", 400, accent)}
{text(y[1], 33, GREETING[0], "Charm", 700, accent)}
{text(y[2], 25, GREETING[1], "Charm", 700, accent)}
{text(y[3], 8.5, CLOSED.upper(), weight=600, fill=ink, extra=caps)}
{text(y[4], 14.5, DATES, weight=700, fill=ink)}
{text(y[5], 7.6, REOPENS, weight=500, fill=ink)}
{text(y[6], 11, THANKS, "Charm", 700, accent)}
</svg></html>"""


def chrome(html, *args):
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "poster.html"
        page.write_text(html, encoding="utf-8")
        subprocess.run(
            ["google-chrome", "--headless", "--allow-file-access-from-files",
             f"--user-data-dir={tmp}/profile", "--hide-scrollbars", *args,
             page.as_uri()], check=True, stderr=subprocess.DEVNULL)


if __name__ == "__main__":
    lines = (80, 116, 150, 178, 195, 208, 228)
    for name, html in {
        "julstangt-a4": poster(297, lines, colour_art(297, (62, 34))),
        "julstangt-a4-svartvit": poster(297, lines, line_art(), "#000", "#000"),
    }.items():
        chrome(html, "--no-pdf-header-footer",
               f"--print-to-pdf={HERE / name}.pdf")
    # 4:5, in the 1080 px width Facebook shows; more is only scaled down
    fb = poster(262.5, (71, 104, 137, 160, 176, 188, 205),
                colour_art(262.5, (48, 24)))
    chrome(fb, "--window-size=1080,1350",
           f"--screenshot={HERE / 'julstangt-facebook.png'}")
