"""The book's scans: the University of Toronto's copy on the Internet Archive
(classicaldiction00anthuoft, 500 ppi), held in data/raw/ia_scans/ as one JP2
zip.  A page is addressed by its LEAF, numbered as the zip numbers them
(0001-1477): the archive's own printed-page map fails in the essay at the
back, and a leaf is what the scan holds whatever it prints."""
from __future__ import annotations

import io
import zipfile
from functools import lru_cache
from pathlib import Path

from PIL import Image

IDENT = "classicaldiction00anthuoft"
ZIP = Path("data/raw/ia_scans") / f"{IDENT}_jp2.zip"


@lru_cache(maxsize=None)
def _zip() -> zipfile.ZipFile:
    if not ZIP.exists():
        raise FileNotFoundError(f"{ZIP} is missing: download {IDENT}_jp2.zip from the Internet Archive")
    return zipfile.ZipFile(ZIP)


def scan(volume: int, leaf: int) -> Image.Image:
    """One leaf at the archive's full resolution."""
    name = f"{IDENT}_jp2/{IDENT}_{leaf:04d}.jp2"
    try:
        data = _zip().read(name)
    except KeyError:
        raise KeyError(f"leaf {leaf} is not in {ZIP.name}") from None
    return Image.open(io.BytesIO(data))


def scan_url(volume: int, leaf: int) -> str:
    """The leaf on the Internet Archive — what a transcription names as its
    source.  The archive counts its leaves from 0."""
    return f"https://archive.org/details/{IDENT}/page/n{leaf - 1}"
