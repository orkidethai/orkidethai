#!/usr/bin/env python3
"""Draw svg/spruce.svg, the spruce behind the orchids in the website's closing
notice, with the poster's own twigs.

Usage: python3 _print/julstangt-2026/web_spruce.py
"""
import math
import random
import re
from collections import defaultdict

from build import ROOT, twig

rng = random.Random(7)
PART = re.compile(r'd="(.*?)" stroke="(.*?)" stroke-width="(.*?)"')
parts = []
for angle, length in [(math.pi - .5, 34), (math.pi + .5, 34), (math.pi, 46),
                      (.5, 34), (-.5, 34), (0, 46)]:
    stem, *needles = PART.findall(twig(rng, 50, 30, angle, length, 9))
    # Every third pair: at this small size the full set clots into leaves
    parts += [stem, *(n for i, n in enumerate(needles) if i // 2 % 3 == 0)]

# One path per colour instead of one per needle keeps the file small
groups = defaultdict(list)
for d, colour, _ in parts:
    groups[colour].append(re.sub(r"\d+\.\d+", lambda m: f"{float(m[0]):.1f}", d))

paths = "".join(f'<path stroke="{c}" d="{"".join(d)}"/>' for c, d in groups.items())
berries = "".join(f'<circle cx="{x}" cy="{y}" r="2.6"/>' for x, y in
                  [(20, 27), (24.5, 31), (19.5, 32.5), (80, 27), (75.5, 31), (80.5, 32.5)])
(ROOT / "svg/spruce.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 60" fill="none" '
    f'stroke-width="1" stroke-linecap="round">{paths}'
    f'<g fill="#c3272f">{berries}</g></svg>\n', encoding="utf-8")
