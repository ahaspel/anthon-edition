"""How a reader browses the book: its letters, its Supplement and its Essay,
each with the article it starts at -> <derived>/volumes.json (the list page
reads it).  The book files I with J and U with V.

    uv run python tools/divisions.py        # part of tools/build_all.sh
"""
import json
import re

from anthon import ANTHON
from anthon.boundaries import ESSAY_LEAF
from anthon.references import SUPPLEMENT_LEAF, _key, _names

_TOGETHER = {"i": "I, J", "j": "I, J", "u": "U, V", "v": "U, V"}


def divisions(rows: list) -> list[dict]:
    """[{label, first}] in the book's order.  A letter starts at the first of
    its articles; a title standing out of the alphabet starts nothing."""
    out, reached = [], "a"
    for row in sorted(rows, key=lambda r: (r["ws_page_start"], r["id"])):
        if row["ws_page_start"] >= ESSAY_LEAF:
            label = "Essay on Measures, Weights, and Moneys"
        elif row["ws_page_start"] >= SUPPLEMENT_LEAF:
            label = "Supplement"
        else:
            letter = _key(_names(row["title"])[0])[:1]
            if letter < reached:
                continue
            reached, label = letter, _TOGETHER.get(letter, letter.upper())
        if label not in [d["label"] for d in out]:
            out.append({"label": label, "first": row["filename"]})
    return out


if __name__ == "__main__":
    rows = json.loads(ANTHON.derived("articles/index.json").read_text(encoding="utf-8"))
    found = divisions(rows)
    ANTHON.derived("volumes.json").write_text(json.dumps([{"volume": 1, "divisions": found}], ensure_ascii=False), encoding="utf-8")
    print("divisions:", " ".join(d["label"] for d in found))
