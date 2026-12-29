"""The book's one figure, the family tree of the Aleuadæ (p. 1432), set as text:
its names in the cells of a table, its lines their edges, as Wikisource sets a
chemical formula (user, 2026-12-28).  A reader can search it, copy it and read
it at any size.

    uv run python tools/family_tree.py

The table stands on the page in the place of the picture (`provenance.regions`);
change the tree HERE and run this again.
"""
from anthon import ANTHON  # noqa: F401  (the book the page belongs to)
from wikikit.scan import supplied

VOLUME, LEAF, ITEM = 1, 1450, "c0f1"
#: The tree is laid on 54 narrow columns, as the print spaces it.  A line runs
#: down one of their edges: the sons of Archedice at 9, 18, 29 and 45; under
#: Scopas I., Creon at 42; the later Eurylochus at 14.
WIDE = 54
#: Each row: the Olympiad, then its cells: (from, to, words, edges).  An edge is
#: a line at the cell's left (l), right (r) or top (t); words stand in the middle
#: of their cell, or at its left (a).  BRACE: a brace from one column to the
#: other, its point at the middle, over the sons in the row below.
BRACE = "brace"
TREE = [
    ("", (5, 53, "{{sc|Aleuas}} Πύῤῥος,", "")),
    ("", (5, 53, "{{sc|King, or Tagus, of Thessaly.}}", "")),
    ("", (5, 53, "Mother Archedice.", "")),
    ("", (9, 18, "", "tl"), (18, 29, "", "tl"), (29, 45, "", "tlr")),
    ("Ol. 40.", (5, 13, "Echecratides.", ""), (18, 29, "", "l"), (29, 45, "", "lr")),
    ("“ 45.", (9, 18, "", "l"), (18, 29, "", "l"), (29, 42, "", "l"), (42, 48, "Scopas I.", "")),
    ("“ 50.", (9, 14, "", "l"), (14, 22, "Eurylochus.", ""), (29, 39, "", "l"), (39, 51, BRACE, "")),
    ("", (9, 29, "", "l"), (29, 39, "", "l"), (39, 45, "Creon.", ""), (45, 52, "Diactorides.", "")),
    ("“ 55.", (9, 26, "", "l"), (26, 32, "Simus.", ""), (42, 52, "", "l")),
    ("", (5, 13, "Echecratides.", ""), (29, 42, "", "lr")),
    ("", (9, 20, "wife Dyseris.", "la"), (29, 39, "", "l"), (39, 45, "Scopas II.", "")),
    ("“ 70.", (9, 20, "", "l"), (25, 33, "Aleuas II.", ""), (42, 52, "", "l")),
    ("", (5, 17, "Antiochus, Tagus.", "a"), (20, 38, BRACE, ""), (42, 52, "", "l")),
    ("", (9, 19, "", "l"), (19, 39, "Thorax, Eurypylus, Thrasydæus.", ""), (42, 52, "", "l")),
    ("“ 80.", (5, 13, "Orestes.", ""), (42, 52, "", "l")),
    ("“ 85.", (42, 52, "", "l")),
    ("“ 90.", (42, 52, "", "l")),
    ("“ 95.", (10, 18, "Eurylochus.", ""), (25, 33, "Aristippus.", ""), (39, 52, "Scopas III., Tagus.", "a")),
    ("", (5, 13, "Medius.", ""), (14, 18, "", "l")),
    ("“ 100.", (9, 14, "", "l"), (14, 18, "", "l")),
    ("“ 105.", (9, 14, "", "l"), (14, 17, "", "l"), (17, 26, "Hellanocrates.", "")),
    ("“ 110.", (9, 10, "", "l"), (10, 18, "Eurylochus.", ""), (18, 25, "Eudicus.", ""), (25, 31, "Simus.", ""),
     (31, 40, "Thrasydæus.", "")),
    ("“ 115.", (5, 13, "Medius.", "")),
]
EDGE = {"l": "border-left", "r": "border-right", "t": "border-top"}


def cell(a: int, b: int, words: str, edges: str) -> str:
    style = ["padding:0"] + [f"{EDGE[e]}:1px solid" for e in edges if e in EDGE]
    if words:
        style += ["text-align:" + ("left" if "a" in edges else "center"), "white-space:nowrap"]
    if "a" in edges and "l" in edges:
        style[0] = "padding:0 0 0 0.5em"
    return f'|colspan="{b - a}" style="{";".join(style)}"|{words or "&nbsp;"}'


def bare(a: int, b: int, style: str = "") -> str:
    return f'|colspan="{b - a}" style="padding:0;height:0.75em;line-height:0{";" * bool(style)}{style}"|'


def brace(a: int, b: int) -> tuple[list[str], list[str]]:
    """The two half rows of a brace: its point, then the arms and their hooks.
    The arms are one line, so no screen's rounding can break them; the point
    tapers into it."""
    mid, line = (a + b) // 2, "1px solid"
    over = [bare(a, mid - 1),
            bare(mid - 1, mid, f"border-right:{line};border-bottom-right-radius:0.6em 0.75em"),
            bare(mid, mid + 1, f"border-left:{line};border-bottom-left-radius:0.6em 0.75em"),
            bare(mid + 1, b)]
    under = [bare(a, a + 1, f"border-top:{line};border-left:{line};border-top-left-radius:0.6em"),
             bare(a + 1, b - 1, f"border-top:{line}"),
             bare(b - 1, b, f"border-top:{line};border-right:{line};border-top-right-radius:0.6em")]
    return over, under


def table() -> str:
    out = ['{| style="table-layout:fixed;width:36.5em;margin:1em auto;border-collapse:separate;border-spacing:0;font-size:90%;line-height:1.5"']
    # a fixed table takes its columns' widths from its first row
    out += ["|-"] + ['|style="padding:0;height:0;line-height:0"|'] * WIDE
    for year, *cells in TREE:
        out += ["|-", f'|colspan="5" style="padding:0 0.6em 0 0;text-align:right;white-space:nowrap"|{year or "&nbsp;"}']
        at, first, under = 5, len(out) - 1, []
        for a, b, words, edges in cells:
            if a < at:
                raise ValueError(f"{year or words}: a cell at {a} begins inside the one before it")
            out += [cell(at, a, "", "")] * (a > at)
            if words == BRACE:
                over, under = brace(a, b)
                out += over
            else:
                out += [cell(a, b, words, edges)]
            at = b
        out += [cell(at, WIDE, "", "")] * (at < WIDE)
        if under:                               # a row in two halves: the rest of it spans both
            out[first:] = [c if "height:0.75em" in c else c.replace("|", '|rowspan="2" ', 1) for c in out[first:]]
            out += ["|-", *under]
    return "\n".join(out + ["|}"])


def main() -> None:
    payload = supplied.read(VOLUME, LEAF)
    payload["provenance"].setdefault("regions", {})[ITEM] = table()
    supplied.write(supplied.reassemble(payload))
    print("the tree of the Aleuadæ: set on p. 1432")


if __name__ == "__main__":
    main()
