"""The book's scans: the University of Toronto's copy on the Internet Archive
(classicaldiction00anthuoft, 500 ppi).  Where the archive's whole JP2 zip is
held (data/raw/ia_scans/), a page is read from it; elsewhere — the desk's
workflow, a contributor's checkout — each is fetched once, the same file, and
cached in data/scans/ (neither ever committed).  A page is addressed by its
LEAF, numbered as the zip numbers them (0001-1477): the archive's own
printed-page map fails in the essay at the back, and a leaf is what the scan
holds whatever it prints."""
from __future__ import annotations

import io
import time
import zipfile
from functools import lru_cache
from pathlib import Path

import requests
from PIL import Image

IDENT = "classicaldiction00anthuoft"
ZIP = Path("data/raw/ia_scans") / f"{IDENT}_jp2.zip"
SCANS = Path("data/scans")
AGENT = {"User-Agent": "anthon-edition/0.1 (+https://github.com/ahaspel/anthon-edition)"}


@lru_cache(maxsize=None)
def _zip() -> zipfile.ZipFile:
    return zipfile.ZipFile(ZIP)


def _whole(data: bytes) -> bool:
    """The image loads to its last byte: a download cut off short is never
    cached."""
    try:
        with Image.open(io.BytesIO(data)) as im:
            im.load()
        return True
    except OSError:
        return False


def _fetched(leaf: int) -> Path:
    """One leaf from the archive, which serves a zip's members singly."""
    path = SCANS / f"leaf{leaf:04d}.jp2"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://archive.org/download/{IDENT}/{IDENT}_jp2.zip/{IDENT}_jp2%2F{IDENT}_{leaf:04d}.jp2"
        for _ in range(3):
            r = requests.get(url, headers=AGENT, timeout=180)
            r.raise_for_status()
            time.sleep(1)
            if _whole(r.content):
                break
        else:
            raise OSError(f"leaf {leaf}: the scan came cut off three times")
        # written whole or not at all: an interrupted write leaves no file
        part = path.with_suffix(".part")
        part.write_bytes(r.content)
        part.replace(path)
    return path


def scan(volume: int, leaf: int) -> Image.Image:
    """One leaf at the archive's full resolution."""
    if not ZIP.exists():
        return Image.open(_fetched(leaf))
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
