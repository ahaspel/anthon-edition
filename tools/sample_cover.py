"""The free sample's cover: the book's (data/epub_cover.jpg) with one line
added in red, "SAMPLE: THE LETTER H", in the title page's own type — each letter is
lifted from the line THE PRINCIPAL PROPER NAMES, which has them all.

    uv run python tools/sample_cover.py      # writes data/epub_cover_volume.jpg"""
from pathlib import Path

import numpy as np
from PIL import Image

DATA = Path(__file__).resolve().parent.parent / "data"
SOURCE_LINE, ROWS, COLUMNS = "THEPRINCIPALPROPERNAMES", (490, 530), (260, 1240)
COLON_BESIDE = (1322, 1352, 215, 285)        # the colon after DICTIONARY: x0, x1, y0, y1
WORDS = "SAMPLE: THE LETTER H"
RED = np.array([140, 38, 24], dtype=float)
SCALE, SPACE, WORD_SPACE, MIDDLE = 1.05, 12, 42, 2036   # the row the added line is centred on

cover = Image.open(DATA / "epub_cover.jpg").convert("RGB")
grey = np.asarray(cover.convert("L"))


def pieces(ink, gap=1):
    """(start, end) of each run of inked columns, runs `gap` apart joined."""
    out = []
    for x in np.flatnonzero(ink.any(axis=0)):
        if out and x - out[-1][1] <= gap:
            out[-1][1] = x + 1
        else:
            out.append([x, x + 1])
    return [(a, b) for a, b in out if ink[:, a:b].sum() > 40]


y0, y1 = ROWS
x0, x1 = COLUMNS
band = grey[y0:y1, x0:x1] < 150
rows = np.flatnonzero(band.any(axis=1))
found = pieces(band)
if len(found) != len(SOURCE_LINE):
    raise SystemExit(f"{len(found)} letters in the source line, not {len(SOURCE_LINE)}: {found}")
top, foot = y0 + rows[0], y0 + rows[-1] + 1
letters = {}
for (a, b), c in zip(found, SOURCE_LINE):
    letters.setdefault(c, cover.crop((x0 + a - 2, top - 2, x0 + b + 2, foot + 2)))
a, b, c, d = COLON_BESIDE
dots = grey[c:d, a:b] < 150
xs, ys = np.flatnonzero(dots.any(axis=0)), np.flatnonzero(dots.any(axis=1))
colon = cover.crop((a + xs[0] - 2, c + ys[0] - 2, a + xs[-1] + 3, c + ys[-1] + 3))
size = letters["H"].height
colon = colon.resize((round(colon.width * .6), round(colon.height * .6)), Image.LANCZOS)

line, x = [], 0
for ch in WORDS:
    if ch == " ":
        x += WORD_SPACE - SPACE
        continue
    glyph = colon if ch == ":" else letters[ch]
    line.append((glyph, x))
    x += glyph.width + SPACE
strip = Image.new("RGB", (x - SPACE, size), cover.getpixel((40, 40)))
for glyph, at in line:
    strip.paste(glyph, (at, size - glyph.height))
strip = strip.resize((round(strip.width * SCALE), round(strip.height * SCALE)), Image.LANCZOS)
# black ink to red, its edges as soft as they were
paper = np.array(cover.getpixel((40, 40)), dtype=float)
ink = np.clip((paper.mean() - np.asarray(strip.convert("L"), dtype=float)) / (paper.mean() - 28), 0, 1)[..., None]
strip = Image.fromarray((paper * (1 - ink) + RED * ink).round().astype(np.uint8))
# centred on the book's own centre: the title's, not the page's
title = np.flatnonzero((grey[205:290] < 150).any(axis=0))
cover.paste(strip, (int((title[0] + title[-1] - strip.width) / 2), MIDDLE - strip.height // 2))
cover.save(DATA / "epub_cover_volume.jpg", quality=92)
print(f"data/epub_cover_volume.jpg: {cover.size[0]} x {cover.size[1]}")
