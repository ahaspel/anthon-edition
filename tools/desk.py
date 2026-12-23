"""The proofreading desk for the Anthon: the engine's (wikikit.scan.desk_site,
which says how it works and what its commands do), with what is the book's own.

    uv run python tools/desk.py site OUT PERSON BRANCH [--each N] [--send-id ID]
    uv run python tools/desk.py index OUT
    uv run python tools/desk.py apply SRC [1:LEAF[-LEAF] ...]
    uv run python tools/desk.py give PERSON 1:LEAF[-LEAF] ...
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from anthon.scans import scan
from wikikit.scan import supplied
from wikikit.scan.desk_site import DeskBook, main

#: The dictionary's first leaf: the front matter before it waits until the
#: text is done.
TEXT_STARTS = {1: 19}

_HEAD = re.compile(r"^\{\{RunningHeader\|([^|{}]*)\|([^|{}]*)\|([^|{}]*)\}\}$")


def _head(volume: int, leaf: int):
    """The running head's number and guide words, or None."""
    if not supplied.path_for(volume, leaf).exists():
        return None
    m = _HEAD.match(supplied.page_parts(supplied.read(volume, leaf)["raw_text"])[0].strip())
    if not m:
        return None
    fields = [f.strip() for f in m.groups()]
    number = next((f for f in fields if f.isdigit()), None)
    return number, [f.rstrip(".") for f in fields if f and not f.isdigit()]


def label(volume: int, leaf: int) -> str:
    """The page as the book numbers it, from its running head (the Supplement
    and the Essay print the number at the head; the dictionary at the foot,
    which the head takes too), with the head's guide words — or, on a page
    whose head holds no number (the dictionary's first, under its title), from
    the next leaf's; else the leaf, how this book's scans are addressed."""
    head = _head(volume, leaf)
    number, words = head or (None, [])
    if number is None and (after := _head(volume, leaf + 1)) and after[0]:
        number = str(int(after[0]) - 1)
    where = f"p. {number}" if number else f"Leaf {leaf}"
    words = " – ".join(dict.fromkeys(words))
    return f"{where} ({words})" if words else where


def _keys(name: str, symbols: str, meaning: str = "") -> dict:
    return {"label": name, "symbols": [{"symbol": s, "meaning": meaning} for s in symbols.split()]}


#: Letters a keyboard lacks, in the palette: those the book's own pages use
#: (counted over the 967 read by 2026-12-23), the Greek ones ten times or more.
KEYS = (
    _keys("Letters", "æ œ Æ Œ §"),
    _keys("Short", "ă ĕ ĭ ŏ ŭ y̆ Ă Ĕ Ĭ Ŏ Ŭ", "a short vowel, as printed"),
    _keys("Long", "ā ē ī ō ū ȳ Ā Ē Ī Ō Ū", "a long vowel, as printed"),
    _keys("Greek", "α β γ δ ε ζ η θ ι κ λ μ ν ξ ο π ρ σ ς τ υ φ χ ψ ω"),
    _keys("Greek accents", "ά έ ή ί ό ύ ώ ὰ ὲ ὴ ὶ ὸ ὺ ᾶ ῆ ῖ ῦ ῶ ϊ ΐ ῃ ῇ ῳ ῷ"),
    _keys("Greek breathings", "ἀ ἄ ἐ ἔ ἰ ἴ ἶ ὀ ὄ ὐ ὔ ὠ ἅ ἑ ἕ ἡ ἱ ἵ ὁ ὅ ὑ ὕ ῥ ῤ ἢ"),
    _keys("Greek capitals", "Ἀ Ἄ Ἐ Ἔ Ἰ Ἴ Ὀ Ὄ Ὠ Ἁ Ἑ Ἕ Ἡ Ἥ Ἱ Ὁ Ὑ Ὕ Ῥ"),
)

HELP = """\
      <p><b>Title-words</b> are in small capitals, in mixed case: {{sc|Cratĕrus}}. Their vowels carry the marks the
      book prints, ˘ over a short one and ¯ over a long one: the <b>Short</b> and <b>Long</b> keys. Never add one that
      is not printed.</p>
      <p><b>Greek</b> is in Greek letters, with every accent and breathing as printed, and never in italic. If you do
      not read Greek, compare it letter by letter; zoom the scan in for the marks.</p>
      <p><b>The page number</b> printed at the foot goes in the middle of the running head: {{RunningHeader|CRA|152|CRA}}.
      A single capital printed at the foot (B, C, D) is the binder's: leave it out.</p>
"""

ANTHON_DESK = DeskBook(
    name="Anthon", repo="ahaspel/anthon-edition", label=label, scan=scan,
    css=Path(__file__).with_name("desk.css"), starts=TEXT_STARTS, keys=KEYS, help=HELP)

if __name__ == "__main__":
    sys.exit(main(ANTHON_DESK, sys.argv[1:], __doc__))
