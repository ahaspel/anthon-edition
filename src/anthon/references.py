"""The Dictionary's own cross-references: ''Vid.'' and the names after it.

    (''Vid.'' Leda.)      ''Vid.'' Romulus, and Roma.      (''Vid.'' Jason, II.)
    (''Vid.'' remarks under the article Hylas.)            ''Vid.'' Supplement.

`cited_names` reads the names; `cite_index` says which article each means.
The book does not always spell a name twice alike (Danaus, Danaüs), marks
vowel lengths in its titles only (Acropolīta), and refers by any of the names
a title sets side by side (Crotōna or Croto), or by the first of a man's names
("Vid. Numa", filed Numa Pompilius) when one title alone begins with it.  "Supplement" means this same
name's article there.  A name found nowhere stays plain text.
"""
from __future__ import annotations

import re
from collections import defaultdict

from wikikit.util.strings import fold_accents

#: The first leaf of the Supplement; the dictionary proper ends before it.
SUPPLEMENT_LEAF = 1427

_CUE = re.compile(r"«I»[Vv]id\.?«/I»")
#: "remarks under the article", "the account of … under the article"
_LEAD = re.compile(r"[.,]?\s*(?:(?:the\s+|some\s+)?(?:remarks|account)\b[^().;«»]{0,60}?\bunder\s+"
                   r"|remarks at the end of\s+)?(?:the\s+)?(?:articles?\s+)?")
_WORD = r"[A-ZÆŒ][^\W\d_]*(?:[’'-][^\W\d_]+)*"
_NAME = re.compile(_WORD + r"(?:\s+(?:(?:ad|et|the|of|de)\s+)?" + _WORD + r")*")
_OF_LIST = re.compile(r",?\s*[IVX]+\b\.?")
_NEXT = re.compile(r"(?:\s*[,;]\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+)")
_NUMBER = re.compile(r"\s+[IVX]+\Z")


def cited_names(text: str) -> list[tuple[int, int]]:
    """The spans of the names after each ''Vid.'' in `text`."""
    spans = []
    for cue in _CUE.finditer(text):
        at = _LEAD.match(text, cue.end()).end()
        while (m := _NAME.match(text, at)):
            spans.append(m.span())
            number = _OF_LIST.match(text, m.end())
            more = _NEXT.match(text, number.end() if number else m.end())
            if not more:
                break
            at = more.end()
    return spans


def _key(name: str) -> str:
    name = re.sub(r"[Ææ]", "ae", re.sub(r"[Œœ]", "oe", name))
    return " ".join(re.findall(r"[a-z]+", fold_accents(name).lower()))


def _loose(key: str) -> str:
    """One key for the spellings the book lets vary: y/i, ae/e, k/c, a doubled
    letter, a Greek ending and its Latin one, an h (Hadrumetum, Adrumetum)."""
    for a, b in (("ae", "e"), ("oe", "e"), ("ei", "i"), ("y", "i"), ("k", "c"), ("ph", "f"), ("h", "")):
        key = key.replace(a, b)
    key = re.sub(r"(.)\1", r"\1", key)
    return re.sub(r"(?:os|on|um)\b", "us", key)


def _names(title: str) -> list[str]:
    """The names a title sets side by side, a forename's initial apart."""
    title = re.sub(r"^(?:[A-Z][a-z]{0,2}['’]?\.\s+)+", "", title)
    return [title, *re.split(r",\s*(?:or\s+|and\s+)?|\s+(?:or|and|vel)\s+", title)]


def _in_supplement(row: dict) -> bool:
    return row["ws_page_start"] >= SUPPLEMENT_LEAF


def cite_index(rows: list):
    """`find(name, self_filename)` -> the article a cited name means."""
    whole, part, loose, first = (defaultdict(list) for _ in range(4))
    supplement, own = {}, {}
    for row in sorted(rows, key=lambda r: r["filename"]):
        fn, (title, *names) = row["filename"], _names(row["title"])
        own[fn] = {_key(n) for n in (title, *names)}
        if _in_supplement(row):
            for n in own[fn]:
                supplement.setdefault(n, fn)
        whole[_key(title)].append(fn)
        for n in names:
            part[_key(n)].append(fn)
        first[_key(title).split(" ")[0]].append(fn)
        for n in {_loose(k) for k in own[fn]}:
            loose[n].append(fn)

    def find(name: str, self_fn: str) -> str | None:
        name = _NUMBER.sub("", name)
        if name.startswith("Supplement"):
            return next((supplement[k] for k in sorted(own.get(self_fn, ()), key=len, reverse=True)
                         if k in supplement and supplement[k] != self_fn), None)
        words = name.split()
        for table in (whole, part):
            for n in range(len(words), 0, -1):
                got = [fn for fn in table.get(_key(" ".join(words[:n])), ()) if fn != self_fn]
                if got:
                    return got[0]                # the dictionary's before the Supplement's
        for got in (first.get(_key(name), ()), loose.get(_loose(_key(name)), ())):
            got = [fn for fn in got if fn != self_fn]
            if len(got) == 1:
                return got[0]
        return None
    return find


def companions(rows: list) -> dict[str, tuple[str, str]]:
    """The dictionary's article and the Supplement's of the same title, each
    linked to the other (user, 2026-12-24)."""
    first, more = {}, {}
    for row in sorted(rows, key=lambda r: r["filename"]):
        (more if _in_supplement(row) else first).setdefault(_key(row["title"]), row["filename"])
    out = {}
    for key in first.keys() & more.keys():
        out[first[key]] = ("More on this name in the Supplement", more[key])
        out[more[key]] = ("This name in the Dictionary", first[key])
    return out
