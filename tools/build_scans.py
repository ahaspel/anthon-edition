"""The scans a reader sees beside the text: each leaf as a JPEG at half the
archive's resolution -> data/derived/scans/vol01_leafNNNN.jpg, the names the
site's pages ask for.  A leaf already made is left; the scans do not change.

    uv run python tools/build_scans.py      # once: about five minutes, 700 MB
"""
from concurrent.futures import ProcessPoolExecutor

from anthon import ANTHON, LAST
from anthon.scans import scan

OUT = ANTHON.derived("scans")


def build(leaf: int) -> int:
    """One leaf written, whole or not at all; how many were made."""
    path = OUT / f"vol01_leaf{leaf:04d}.jpg"
    if path.exists():
        return 0
    im = scan(1, leaf)
    im.reduce = 1                       # JPEG 2000 holds the half size within it
    part = path.with_suffix(".part")
    im.convert("RGB").save(part, "JPEG", quality=60, optimize=True, progressive=True)
    part.replace(path)
    return 1


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(5) as pool:
        made = sum(pool.map(build, range(1, LAST + 1), chunksize=8))
    print(f"scans: {made} made, {len(list(OUT.glob('*.jpg')))} in all")
