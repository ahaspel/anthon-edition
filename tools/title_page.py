"""The book's title page, for its home page, as britannica11.org shows its
own: the 1852 Library of Congress copy (classicaldiction00anth_0, leaf n6),
cleaned.  The text is transcribed from the Toronto scan
(classicaldiction00anthuoft), which lacks its title page; the 1852 copy is
from the same stereotype plates — 97-99% of its pages break at the same word
as Toronto's (measured 2026-10-07 from the archive's per-page OCR) — and its
paper is the cleanest of the dated copies.

    uv run python tools/title_page.py

1. The paper's own tone, estimated across the page (the page with its ink
   filled in by the paper's median, shrunk, blurred, grown back), is divided
   out: the page is evenly lit.
2. One rule for the whole page: anything lighter than the ink is paper.  A
   smooth ramp between paper and ink keeps the type's edges soft — no patch
   anywhere for the eye to find.  This also takes the verso's show-through,
   which is fainter than any ink.
3. The library's marks: the blue Library of Congress stamp by its colour (no
   printed ink here is blue); the pencil shelf number and the pencil tick and
   smudge at ANTHON, darker than show-through, by boxes in blank paper
   (located by eye on the scan, with a pixel grid).
4. Cropped to the page.

Fetches the leaf once into data/scans/ (never committed); writes
site/title_page.jpg."""
import io
from pathlib import Path

import numpy as np
import requests
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
SOURCE = "https://archive.org/download/classicaldiction00anth_0/page/n6.jpg"
CACHE = ROOT / "data" / "scans" / "classicaldiction00anth_0_n6.jpg"
OUT = ROOT / "site" / "title_page.jpg"
PAPER = np.array([240, 235, 224], dtype=float)       # a light cream
INK = np.array([28, 26, 24], dtype=float)            # printing ink, near black
#: lightness (0-1, of the evened page) at which ink starts and is full
PAPER_FROM, INK_FROM = 0.80, 0.45
#: pencil marks, (x0, y0, x1, y1) in the scan's pixels: all in blank paper
PENCIL = {
    "shelf number": (140, 1895, 430, 2135),
    "tick above ANTHON": (883, 2055, 940, 2119),
    "the tick's tail": (883, 2115, 908, 2124),
    "smudge below ANTHON": (908, 2161, 948, 2183),
}
CROP = (40, 30, -25, -40)

if not CACHE.exists():
    r = requests.get(SOURCE, headers={"User-Agent": "anthon-edition/0.1 (+https://github.com/ahaspel/anthon-edition)"}, timeout=180)
    r.raise_for_status()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_bytes(r.content)
src = Image.open(io.BytesIO(CACHE.read_bytes())).convert("RGB")
a = np.asarray(src).astype(float)
gray = a.mean(axis=2)

# 1. even the light
inked = gray < np.percentile(gray, 60) - 40
filled = a.copy()
filled[inked] = np.median(a[~inked], axis=0)
bg = np.stack([np.asarray(Image.fromarray(filled[..., c].astype(np.uint8))
                          .resize((src.width // 16, src.height // 16))
                          .filter(ImageFilter.GaussianBlur(6))
                          .resize(src.size, Image.BICUBIC), dtype=float)
               for c in range(3)], axis=2)
light = np.clip((a / np.maximum(bg, 1)).mean(axis=2), 0, 1.2)     # 1 = paper

# 2. paper or ink, by lightness
ink = np.clip((PAPER_FROM - light) / (PAPER_FROM - INK_FROM), 0, 1)

# 3. the marks
blue = (a[..., 2] - a[..., 0] > 6) & (gray > 110)
ink[blue] = 0
for x0, y0, x1, y1 in PENCIL.values():
    ink[y0:y1, x0:x1] = 0

# 4. specks: ink with almost no other ink within SPECK_REACH px.  A letter of
#    type always has neighbours; a fleck of dirt in the margin has none.
SPECK_REACH, SPECK_MAX = 80, 260          # px; ink pixels in the window
solid = (ink > 0.5).astype(np.int64)
c = np.pad(solid.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
h, w = solid.shape
y0s, y1s = np.clip(np.arange(h) - SPECK_REACH, 0, h), np.clip(np.arange(h) + SPECK_REACH + 1, 0, h)
x0s, x1s = np.clip(np.arange(w) - SPECK_REACH, 0, w), np.clip(np.arange(w) + SPECK_REACH + 1, 0, w)
near = (c[y1s][:, x1s] - c[y0s][:, x1s] - c[y1s][:, x0s] + c[y0s][:, x0s])
speck = (ink > 0) & (near < SPECK_MAX)
cells = {}
for y, x in zip(*np.nonzero(speck & (ink > 0.5))):
    cells.setdefault((y // 60, x // 60), []).append((y, x))
for (cy, cx), px in sorted(cells.items()):
    ys, xs = zip(*px)
    print(f"  speck at x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}: {len(px)} px")
ink[speck] = 0

out = PAPER * (1 - ink[..., None]) + INK * ink[..., None]
x0, y0, x1, y1 = CROP
page = Image.fromarray(out[y0:y1, x0:x1].astype(np.uint8))
OUT.parent.mkdir(parents=True, exist_ok=True)
page.save(OUT, quality=92)
print(f"{OUT.relative_to(ROOT)}: {page.size[0]} x {page.size[1]}")
