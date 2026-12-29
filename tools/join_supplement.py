"""Read the Supplement into the articles it continues (`anthon.supplement`):
one article for each name, and the old address of each Supplement article
leading to it -> <derived>/moved/.

    uv run python tools/join_supplement.py      # part of tools/build_all.sh,
                                                # between corpus-export and post_export
"""
import json
import re

from anthon import ANTHON
from anthon.supplement import _CUE, END, START, _TITLE, join, pairs, placed
from wikikit.export.corpus import write_payload
from wikikit.export.sections import detect_sections
from wikikit.render.page_markers import signature


def main() -> None:
    home, moved = ANTHON.derived("articles"), ANTHON.derived("moved")
    index = json.loads((home / "index.json").read_text(encoding="utf-8"))
    rows = {r["filename"]: r for r in index}
    read = {}

    def article(fn: str) -> dict:
        if fn not in read:
            read[fn] = json.loads((home / fn).read_text(encoding="utf-8"))
        return read[fn]

    moved.mkdir(exist_ok=True)
    for old in moved.glob("*.json"):
        old.unlink()
    joined, others = pairs(index)
    if not joined:
        raise SystemExit("STOPPED: no Supplement articles: joined already? run corpus-export first")
    gone = set()
    for fn, more in joined:
        main, extra = article(fn), [article(f) for f in more]
        bare = not re.sub(r"«[^»]*»|[\s.]", "", _CUE.sub("", _TITLE.sub("", main["body"])))
        body = main["body"]
        for x in extra:
            body = join(main["title"], body, x["body"])
        body, keys = placed(body, main, extra, lambda text, at: signature(text, at, 1))
        assert START not in body and END not in body
        main |= {"body": body, "page_keys": keys, "body_span": len(body), "sections": detect_sections(body),
                 "also_printed": [{"words": "Supplement", "pages": sorted({str(k["page"]) for x in extra for k in x["page_keys"]}, key=int),
                                   "leaf_start": min(x["leaf_start"] for x in extra),
                                   "leaf_end": max(x["leaf_end"] for x in extra)}]}
        quality = main["source_quality"]
        quality["transcribed_pages"] = sorted({*quality["transcribed_pages"], *(p for x in extra for p in x["source_quality"]["transcribed_pages"])})
        row = rows[fn]
        row["body_length"] = sum(r["body_length"] for r in (row, *(rows[f] for f in more)))
        if bare:
            row["body_start"] = rows[more[0]]["body_start"]
            row["title"] = main["title"] = extra[0]["title"]
        write_payload(home / fn, main)
        for f, x in zip(more, extra):
            first = x["sections"][0]["slug"] if x["sections"] and not bare else None
            slugs = {s["slug"] for s in main["sections"]}
            section = next((s for s in (first and f"supplement-{first}", first) if s in slugs), None)
            (moved / f).write_text(json.dumps({"moved_to": fn, "section": section}), encoding="utf-8")
            (home / f).unlink()
            gone.add(f)
    for fn, to in others.items():                       # ALEUAS. Vid. Supplement: it is under ALEUADÆ
        other, name = article(fn), re.split(r",? (?:or|and) ", rows[to]["title"])[0]
        other["body"] = re.sub(r"Supplement", f"«LN[cite]:{name}|{name}«/LN»", other["body"], count=1)
        write_payload(home / fn, other)
    (home / "index.json").write_text(json.dumps([r for r in index if r["filename"] not in gone],
                                                indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"the Supplement: {len(gone)} articles read into {len(joined)}; {len(others)} point to them")


if __name__ == "__main__":
    main()
