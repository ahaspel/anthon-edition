"""The page maps the export reads (wikikit.export.pages), written from the
book's own numbering (`anthon.printed_page`): leaf -> printed page, and leaf ->
scan leaf, which here are one (our pages ARE the scan's leaves).

    uv run python tools/page_maps.py        # part of tools/build_all.sh
"""
import json

from anthon import ANTHON, LAST, printed_page

def shown(leaf: int):
    """The page as the scan viewer reads it: a number, or what is printed."""
    page = printed_page(leaf)
    return int(page) if page and str(page).isdigit() else page


leaves = range(1, LAST + 1)
for name, page in (("printed_pages.json", printed_page), ("scan_map.json", str),
                   ("printed_pages_leaf.json", shown)):
    out = ANTHON.derived(name)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"1": {str(n): page(n) for n in leaves if page(n)}}), encoding="utf-8")
