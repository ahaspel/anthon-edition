"""What becomes of a word broken over the foot of a page -> data/hyphen_map.json.

Our readings join a word broken at a line's end; one broken at a page's foot
("lib-" / "erated") is in two pages, and meets its other half only when the
volume is joined.  Such a word is one word, unless the book prints the compound
with its hyphen, and more often, elsewhere.  The engine's body producer reads
the map (`elements._dehyphenate`).

    uv run python tools/build_hyphen_map.py        # part of tools/build_all.sh
"""
import json
import re
from collections import Counter

from anthon import ANTHON
from wikikit.source_pages import load_supplied
from wikikit.util.strings import LETTER as _L

_NOINCLUDE = re.compile(r"<noinclude>.*?</noinclude>", re.S)


def build() -> dict[str, str]:
    bodies = [_NOINCLUDE.sub("", page["raw_text"]).strip() for _, page in load_supplied()]
    text = "\n".join(bodies).lower()
    solid = Counter(re.findall(rf"{_L}{{2,}}", text))
    hyphened = Counter(re.findall(rf"(?<!{_L})({_L}{{2,}}-{_L}{{2,}})", text))
    out = {}
    for before, after in zip(bodies, bodies[1:]):
        x = re.search(rf"({_L}{{2,}})-\Z", before)
        y = re.match(rf"{_L}{{2,}}", after)
        if x and y:
            a, b = x[1].lower(), y[0].lower()
            out[f"{a}-{b}"] = "keep" if hyphened[f"{a}-{b}"] > solid[a + b] else "drop"
    return out


if __name__ == "__main__":
    mp = build()
    out = ANTHON.data_path("hyphen_map.json")
    out.write_text(json.dumps(mp, indent=0, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {out}: {dict(Counter(mp.values()))}", [k for k, v in mp.items() if v == "keep"])
