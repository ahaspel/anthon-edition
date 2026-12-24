"""Where the Dictionary's articles start: a paragraph opening with its
TITLE-WORD in small capitals.

The engine asks each book where its articles start (`Corpus.article_starts`)
and hands it the volume's clean stream.  Anthon answers by typography —

    {{sc|Abæ}}, I. a city of Phocis, near and to the right of Elatea …
    {{sc|Androclīdes}}, a Theban who defended the democratical …
    C. {{sc|Aculeo}}, a Roman knight …            (a forename's initial first)

A census of the whole dictionary and Supplement (2026-12-24), every title-word
set against the alphabet, found no article opening any other way.  The book
files I with J and U with V.

Small capitals that open no article:
  * a sub-entry's, inside its article after its number — "II. {{sc|Castellum
    Baldum}}" — which never opens a paragraph;
  * a word that happens to stand first on a page, its paragraph running on
    from the page before ("the Darsi / or {{sc|Dardi}}").  The stream joins
    such a page with ONE line break; a paragraph is a blank line.

The Supplement takes up the dictionary's lists — "{{sc|Alexander}}, IV. … the
Paphlagonian" — so a number above I. is no sign of a continued paragraph.

The Essay on Measures, Weights, and Moneys at the back is one article, opening
at its own title; its numbered sections are not articles.
"""
from __future__ import annotations

import re

#: a forename's initial or two before the title-word: "C.", "Cn.", "M'."
_INITIALS = r"(?:[A-Z][a-z]{0,2}['’]?\.[ \t]+){0,2}"
_TITLE_WORD = re.compile(r"(?:\A|\n[ \t]*\n)\s*(" + _INITIALS + r"\{\{sc\|)")


def article_starts(stream: str, page_keys: list, section_keys: list) -> list[int]:
    """Offsets in `stream` where an article's title-word begins."""
    essay = next((off for off, page in page_keys if page >= ESSAY_LEAF), len(stream))
    starts = [m.start(1) for m in _TITLE_WORD.finditer(stream, 0, essay)]
    return starts + ([essay] if essay < len(stream) else [])


#: The leaf of the Essay's title page; everything from it on is the Essay.
ESSAY_LEAF = 1455
