#!/usr/bin/env python3
"""Compare the prices in _data/menu.yml with the printed menu PDF.

Usage:
    python3 _tools/check_menu.py [path/to/menu.pdf]

Defaults to pdfs/Orkide_Thai_Meny.pdf. Needs `mutool` (MuPDF) and PyYAML.
Exits non-zero and lists every difference if the two disagree.

Numbered dishes are matched by number. Unnumbered lines (sushi, bowls,
extras) are matched by name and price, since the same name can appear in
more than one section.

Also lists every menu text that has no English in _data/menu_en.yml, since
the /en/ pages would show it in Swedish.
"""

import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PRICE = re.compile(r"^(\d+):-$")
NUMBER = re.compile(r"^([A-Z]?\d+|[A-Z])\.$")
SAME_LINE = 4  # points; a dish name, its number and its price share a baseline
NUMBER_GAP = 30  # points; a dish number sits just left of its name


def norm(name):
    return " ".join(name.upper().split())


def pdf_lines(pdf):
    out = subprocess.run(
        ["mutool", "draw", "-q", "-F", "stext.json", "-o", "-", str(pdf)],
        check=True, capture_output=True, text=True,
    ).stdout
    pages = []
    for page in json.loads(out)["pages"]:
        lines = []
        for block in page["blocks"]:
            for line in block.get("lines", []):
                text = line["text"].strip()
                if text and not re.fullmatch(r"[.\s]+", text):
                    lines.append({"x": line["bbox"]["x"], "y": line["bbox"]["y"], "t": text})
        pages.append(lines)
    return pages


def join_split_prices(lines):
    """Some prices come out as "157" and ":-" on separate fragments."""
    for line in lines:
        if line["t"].isdigit():
            if any(o["t"] == ":-" and abs(o["y"] - line["y"]) <= SAME_LINE and 0 < o["x"] - line["x"] < 30
                   for o in lines):
                line["t"] += ":-"
    return [l for l in lines if l["t"] != ":-"]


def read_pdf(pdf):
    numbered, named = {}, Counter()
    pages_lines = []
    for lines in pdf_lines(pdf):
        lines = join_split_prices(lines)
        prices = [l for l in lines if PRICE.match(l["t"])]
        others = [l for l in lines if not PRICE.match(l["t"])]
        for p in prices:
            # The dish name is the nearest text to the left of the price on the
            # same baseline; anything further left belongs to another column.
            row = [l for l in others if abs(l["y"] - p["y"]) <= SAME_LINE and l["x"] < p["x"]
                   and not NUMBER.match(l["t"])]
            if not row:
                continue  # e.g. "Onsdag-fredag 144:-" is a single line, read below
            name = max(row, key=lambda l: l["x"])
            price = int(PRICE.match(p["t"]).group(1))
            nums = [l for l in others if NUMBER.match(l["t"]) and abs(l["y"] - name["y"]) <= SAME_LINE
                    and 0 < name["x"] - l["x"] <= NUMBER_GAP]
            if nums:
                numbered[NUMBER.match(nums[0]["t"]).group(1)] = (norm(name["t"]), price)
            else:
                named[(norm(name["t"]), price)] += 1
        pages_lines.append(lines)
    return numbered, named, pages_lines


def lunch_price(pages_lines, heading):
    """The price sits on the line just below its heading, e.g. "Onsdag-fredag 144:-"."""
    for lines in pages_lines:
        for h in lines:
            if norm(h["t"]) == heading:
                below = sorted((l for l in lines if 0 < l["y"] - h["y"] <= 40 and abs(l["x"] - h["x"]) <= 60),
                               key=lambda l: l["y"])
                for l in below:
                    m = re.search(r"(\d+):-", l["t"])
                    if m:
                        return int(m.group(1))
    return None


def read_yaml():
    data = yaml.safe_load((ROOT / "_data" / "menu.yml").read_text(encoding="utf-8"))
    numbered, named = {}, Counter()
    for section in data["sections"]:
        for group in section["groups"]:
            for item in group["items"]:
                if "nr" in item:
                    numbered[str(item["nr"])] = (norm(item["name"]), item["price"])
                else:
                    named[(norm(item["name"]), item["price"])] += 1
    return numbered, named, data["lunch"]


def menu_texts(data):
    """Every text in menu.yml that the /en/ pages translate."""
    texts = [data["page2_title"]] + [n["label"] for n in data["nav"]]
    for section in data["sections"]:
        texts += [section["title"], section.get("intro"), section.get("note")]
        for group in section["groups"]:
            texts += [group.get("title"), group.get("note")]
            for item in group["items"]:
                texts += [item["name"], item.get("desc")] + (item.get("parts") or [])
    lunch = data["lunch"]
    texts += [lunch["days"], lunch["hours"], lunch["takeaway_desc"], lunch["headline"]]
    for row in lunch["rows"]:
        texts += [row["label"]] + row["items"]
    return [t for t in dict.fromkeys(texts) if t]


def missing_english():
    data = yaml.safe_load((ROOT / "_data" / "menu.yml").read_text(encoding="utf-8"))
    english = yaml.safe_load((ROOT / "_data" / "menu_en.yml").read_text(encoding="utf-8"))
    return [t for t in menu_texts(data) if str(t) not in english]


def main():
    pdf = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "pdfs" / "Orkide_Thai_Meny.pdf"
    pdf_num, pdf_named, pages_lines = read_pdf(pdf)
    yml_num, yml_named, lunch = read_yaml()
    problems = []

    for nr in sorted(set(pdf_num) | set(yml_num), key=lambda n: (len(n), n)):
        if nr not in yml_num:
            problems.append(f"nr {nr}: in PDF ({pdf_num[nr][0]} {pdf_num[nr][1]}:-) but missing from menu.yml")
        elif nr not in pdf_num:
            problems.append(f"nr {nr}: in menu.yml but not found in PDF")
        elif pdf_num[nr][1] != yml_num[nr][1]:
            problems.append(f"nr {nr} {yml_num[nr][0]}: menu.yml {yml_num[nr][1]}:-, PDF {pdf_num[nr][1]}:-")

    for key in sorted(set(pdf_named) | set(yml_named)):
        if pdf_named[key] != yml_named[key]:
            problems.append(f"{key[0]} {key[1]}:-: {yml_named[key]}x in menu.yml, {pdf_named[key]}x in PDF")

    for heading, field in (("LUNCHBUFFÉ", "buffet_price"), ("TAKE AWAY", "takeaway_price")):
        found = lunch_price(pages_lines, heading)
        if found != lunch[field]:
            in_pdf = f"{found}:-" if found is not None else "not found"
            problems.append(f"{heading}: menu.yml {lunch[field]}:-, PDF {in_pdf}")

    untranslated = missing_english()
    for text in untranslated:
        problems.append(f"no English in menu_en.yml: {text!r}")

    checked = len(yml_num) + sum(yml_named.values()) + 2
    if problems:
        print(f"{len(problems)} problem(s) in menu.yml (prices checked against {pdf.name}):")
        for p in problems:
            print("  " + p)
        return 1
    print(f"OK: all {checked} prices in menu.yml match {pdf.name}, and every menu text has English")
    return 0


if __name__ == "__main__":
    sys.exit(main())
