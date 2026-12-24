"""What an article is called, and where it ends.

The title is the run of small capitals it opens with: the title-word, the
other spellings and names the book sets beside it, and a forename in small
capitals after a comma —

    {{sc|Crotōna}} or {{sc|Croto}} (Κρότων), now …        Crotōna or Croto
    {{sc|Castor}} and {{sc|Pollux}}, sons of …            Castor and Pollux
    {{sc|Adrĭa}}, {{sc|Atrĭa}}, or {{sc|Hadrĭa}}, I. …    Adrĭa, Atrĭa, or Hadrĭa
    {{sc|Donātus}}, {{sc|Ælius}}, I. a grammarian …       Donātus, Ælius
    C. {{sc|Aculeo}}, a Roman knight …                    C. Aculeo

What follows in plain type is text ("Caligŭla, Caius Cæsar …, son of"), and so
is a number: "I." there begins the list of those who bear the name.

One name is numbered as its kings are, ALEXANDER, whose kings have a paragraph
each under the heading of their kingdom.  Each is an article, its number part
of its title and its kingdom told beside it (user, 2026-12-24).
"""
from __future__ import annotations

import re

_SC = r"\{\{sc\|(?:[^{}]|\{\{[^{}]*\}\})*\}\}"
_TITLE = re.compile(r"\s*(?:[A-Z][a-z]{0,2}['’]?\.[ \t]+){0,2}" + _SC
                    + r"(?:,?[ \n]+(?:(?:or|and|vel)[ \n]+)?(?!\{\{sc\|-)" + _SC + r")*")
#: the Essay's title page, one title over several centred lines
_ESSAY = re.compile(r"\s*(?:\{\{nop\}\}\s*)?\{\{c\|AN\}\}\s*\{\{c\|ESSAY\}\}(?:\s*\{\{c\|[^{}\n]*\}\})*?\s*\{\{c\|GREEKS AND ROMANS\.\}\}")
_KING = re.compile(r"\s*\{\{sc\|Alexander\}\} [IV]+\.(?:, [IV]+\.)*")
#: A heading standing at an article's foot is the next one's: a letter's
#: ("B."), a kingdom's over its kings.
_HEADING_AT_FOOT = re.compile(r"(?:\n[ \t]*\n\s*(?:\{\{c\|[^\n]*\}\}|'*[A-Z]\.'*)[ \t]*)+\s*\Z")

#: how each king's paragraph begins, after his number
_KINGDOMS = {
    "Macedonia": ("I., son of Amyntas", "II., son of Amyntas II", "III., surnamed the Great",
                  "IV., son of Alexander the Great", "V., son of Cassander"),
    "Epirus": ("I., surnamed Molossus", "II., son of the celebrated Pyrrhus"),
    "Syria": ("I., surnamed Bala", "II., surnamed Zabina"),
    "Judæa": ("I., Jannæus", "II., son of Aristobulus", "III., son of Herod"),
    "Egypt": ("I., II., III.",),
}


def title_end(opening: str) -> int | None:
    """Where the title at the head of `opening` ends."""
    m = _KING.match(opening) or _ESSAY.match(opening) or _TITLE.match(opening)
    return m.end() if m else None


def title_qualifier(opening: str) -> str | None:
    """An Alexander's kingdom."""
    if not _KING.match(opening):
        return None
    after = opening.split("}} ", 1)[1]
    return next((kingdom for kingdom, kings in _KINGDOMS.items() if after.startswith(kings)), None)


def article_end(body: str) -> int:
    """The length of `body` before any heading that stands over the next."""
    m = _HEADING_AT_FOOT.search(body)
    return m.start() if m else len(body)
