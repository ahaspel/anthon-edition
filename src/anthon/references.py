"""The Dictionary's own cross-references, and the numbered parts they point to.

    (''Vid.'' Leda.)      ''Vid.'' Romulus, and Roma.      (''Vid.'' Jason, II.)
    (''Vid.'' remarks under the article Hylas.)
    (Consult remarks under the articles Eteocles and Polynices.)
    (''Vid.'' No. II.)    (''Vid.'' Carthago, § 4.)        (Consult preceding article.)

`cited_names` reads the names, each with its number; `cite_index` says which
article, and which part of it, each means; `article_parts` finds the parts.
The book does not always spell a name twice alike (Danaus, Danaüs), marks
vowel lengths in its titles only (Acropolīta), and refers by any of the names
a title sets side by side (Crotōna or Croto), or by the first of a man's names
("Vid. Numa", filed Numa Pompilius) when one title alone begins with it.  A
name found nowhere stays plain text; so does "Vid. Supplement", for a line under
the heading says it (`companions`; the user, 2026-12-25).
"""
from __future__ import annotations

import re
from collections import defaultdict

from wikikit.util.strings import fold_accents

#: The first leaf of the Supplement; the dictionary proper ends before it.
SUPPLEMENT_LEAF = 1427

_ON = r"(?:«(?:I|SC)»)*"
_OFF = r"(?:«/(?:I|SC)»)*"
_ROMAN = r"[IVX]+\b"
_WORD = rf"(?!{_ROMAN})[A-ZÆŒ][^\W\d_]*(?:[’'-][^\W\d_]+)*"
_NAME = re.compile(rf"{_ON}(?P<name>{_WORD}(?:\s+(?:(?:ad|et|the|of|de)\s+)?{_WORD})*(?:\s+lex\b)?)\.?{_OFF}")
#: What a name's number looks like: "Jason, II.", "Brutus I.", "Hellas, § 1"
_PART = re.compile(rf",?\s*(?:No\.\s*)?(?P<n>{_ROMAN}|§\s?\d+)")
_OWN_PART = re.compile(rf"\s*(?P<whole>No\.\s*{_ROMAN})")
_NEIGHBOUR = re.compile(r"\s*(?:the\s+)?(?P<whole>(?:preceding|previous|following)\s+article\b)")
#: "remarks under the article", "the account of … under the article", "however,"
_LEAD = re.compile(r"[.,]?\s*(?:(?:however|also|farther)\b,?\s*)?"
                   r"(?:(?:the\s+|some\s+)?(?:remarks|account)\b[^().;«»]{0,60}?\bunder\s+"
                   r"|remarks (?:at|near|towards) the \w+ of\s+)?(?:the\s+)?(?:articles?\s+)?")
_VID = re.compile(r"\b[Vv]id\.?(?:«/I»)?")
#: "under the article Mesembria", "consult the articles: Achaia, Æolia"
_ARTICLE = re.compile(r"\b[Aa]rticles?:?\s+(?:on\s+)?")
_CONSULT = re.compile(r"\b(?:[Cc]onsult|[Cc]ompare)\s+(?:(?:the\s+)?remarks\s+(?:under|in)\s+)?"
                      r"(?=(?:the\s+)?(?:preceding|previous|following)\s+article\b)")
_WHICH_SEE = re.compile(rf"(?P<name>{_ON}{_WORD}(?:\s+{_WORD})*{_OFF}),? which see\b")
_NEXT = re.compile(r"(?:\s*[,;]\s*(?:and\s+|or\s+)?|\s+(?:and|or)\s+)(?:also\s+)?")


def _after(text: str, at: int) -> list[tuple[int, int]]:
    """The names standing one after another from `at`."""
    if m := _OWN_PART.match(text, at) or _NEIGHBOUR.match(text, at):
        return [m.span("whole")]
    spans = []
    while m := _NAME.match(text, at):
        number = _PART.match(text, m.end())
        if m["name"].startswith("Supplement"):
            break
        # with a number after it, the markers round the name are inside the span
        spans.append((m.start(), number.end()) if number else m.span("name"))
        more = _NEXT.match(text, number.end() if number else m.end())
        if not more:
            break
        at = more.end()
    return spans


def cited_names(text: str) -> list[tuple]:
    """The spans of the names the book refers to in `text`, in order.  Under a
    number, "preceding article" is the number before."""
    spans = set()
    for cue in _VID.finditer(text):
        spans.update(_after(text, _LEAD.match(text, cue.end()).end()))
    for cue in (*_ARTICLE.finditer(text), *_CONSULT.finditer(text)):
        spans.update(_after(text, cue.end()))
    for m in _WHICH_SEE.finditer(text):
        name = _NAME.match(text, m.start())
        spans.add(name.span("name"))
    out = []
    for a, b in sorted(spans, key=lambda s: (s[0], -s[1])):
        if not out or a >= out[-1][1]:
            out.append((a, b))
    parts = [p for p in article_parts(text) if p[1][0] != "§"]
    for i, (a, b) in enumerate(out):
        before = [n for at, n in parts if at < a]
        if before[1:] and re.match(r"(?:preceding|previous)\s", text[a:b]):
            out[i] = (a, b, f"No. {before[-2]}")
    return out


# -- the numbered parts ------------------------------------------------------
_ROMANS = [t + o for t in ("", "X", "XX", "XXX", "XL")
           for o in ("", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX")][1:]
#: the first opens the article, at once or after the name's Greek and a word or
#: two; never after a word, whose number it would be ("Justinian I.")
_FIRST = re.compile(r"\A(?:«TITLE:.*?«/TITLE»)?(?:\([^()]*\)|[^.()]){0,160}?"
                    r"(?:\A|(?<=[»,)])\s*)(?P<n>[IVX]+)\.(?=[\s«])", re.S)
#: the rest each follow a dash (worn away here and there after a bracket), or
#: open a paragraph; some have lost their stop
_LATER = re.compile(r"(?:(?:—\s?|«P»\s*)(?P<n>[IVX]+\b)(?:[.,]+|(?<=[IVX]{2}))(?=[\s«])"
                    r"|(?<=\.\) )(?P<worn>[IVX]{2,})\.(?=\s[A-ZÆŒ«]))")
#: "4. ''History of Carthage.''", centred: what "§ 4" means
_HEADING = re.compile(r"«CTR»(?:§\s?)?(?P<n>\d+)\.\s")


def article_parts(body: str) -> list[tuple[int, str]]:
    """Where each part the book numbers begins, and its number.  They count
    up; a numeral out of turn is some other list's."""
    out, last = [], 0
    if m := _FIRST.match(body):
        out.append((m.start("n"), m["n"]))
        last = _ROMANS.index(m["n"]) + 1 if m["n"] in _ROMANS else 0
    for m in _LATER.finditer(body):
        name = m["n"] or m["worn"]
        n = _ROMANS.index(name) + 1 if name in _ROMANS else 0
        # a number may be misprinted, and the Supplement passes some over
        if last < n <= max(last, 1) + (1 if m["worn"] else 3):
            out.append((m.end("n") - len(name) if m["n"] else m.start("worn"), name))
            last = n
    seen = set()
    for m in _HEADING.finditer(body):
        if m["n"] not in seen:                  # Gallia counts again within a part
            seen.add(m["n"])
            out.append((m.start("n"), f"§ {m['n']}"))
    return out


# -- what the names mean -----------------------------------------------------
#: Names the book refers to that it files under another spelling or form
#: (matched by hand, 2026-12-25): name -> title.
_FILED = {
    "Corinth": "Corinthus", "Ceraunia": "Ceraunii", "Pallantides": "Pallantidæ",
    "Lepidus": "Lepidi", "Parvadres": "Paryades", "Haruspex": "Haruspices", "Clupea": "Clypea",
    "Danaparis": "Danaperis", "Metellus": "Metelli", "Falernum": "Falernus Ager", "Cyme": "Cyma",
    "Hesiod": "Hesiodus", "Elysium": "Elysii Campi", "Gallo-Græcia": "Gallogræcia",
    "Laconia": "Laconica", "Hippolyta": "Hippolyte", "Papia-Poppæa Lex": "Papia Lex",
    "Spolia Opima": "Opima Spolia", "Leucothoë": "Leucothea", "Parthenii": "Partheniæ",
    "Archon": "Archontes", "Flevo": "Flevus", "Rhoxolani": "Rhoxalani", "Sangaris": "Sangarius",
    "Pœnicum Bellum": "Punicum Bellum", "Mithras": "Mithra", "Progne": "Procne",
    "Adrasteia": "Adrastea", "Pinarius": "Pinarii", "Egypt": "Ægyptus", "Iuverna": "Juvernia", "Tartarus": "Tartaru",
}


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
    if re.search(r"\b(?:or|and|vel|ad)\b", title):
        return [title, *re.split(r",\s*(?:or\s+|and\s+)?|\s+(?:or|and|vel)\s+", title)]
    # "Hortensius, Quintus": one man, and "Quintus" is no name for him
    last, _, rest = title.partition(", ")
    return [title, last, f"{rest} {last}"] if rest else [title]


_NUMBER = re.compile(rf",?\s*(?:No\.\s*)?(?P<n>{_ROMAN}|§\s?\d+)\Z")
_FILED_KEYS = {_key(name): _key(title) for name, title in _FILED.items()}

#: Numbers the book gives wrongly: (the article, what it says) -> the part it
#: means.  Its two Herods are Agrippa VI. and VII., its last Mithradates VI.
_MISNUMBERED = {("herodes", "Agrippa V"): "VI", ("herodes", "Agrippa VI"): "VII",
                ("tigranes", "Mithradates VII"): "VI"}


def _in_supplement(row: dict) -> bool:
    return row["ws_page_start"] >= SUPPLEMENT_LEAF


def cite_index(rows: list):
    """`find(name, self_filename)` -> the article a cited name means, with the
    part its number names: (filename, "II").  A number may name a part of the
    article it stands in ("Vid. Sappho II", in Sappho)."""
    order = [r["filename"] for r in sorted(rows, key=lambda r: r.get("id", 0))]
    place = {fn: i for i, fn in enumerate(order)}
    whole, part, loose, first = (defaultdict(list) for _ in range(4))
    own, numbered = {}, {}
    for row in sorted(rows, key=lambda r: r["filename"]):
        fn, (title, *names) = row["filename"], _names(row["title"])
        own[fn] = {_key(n) for n in (title, *names)}
        whole[_key(title)].append(fn)
        if not _in_supplement(row):
            numbered[_key(title)] = max(numbered.get(_key(title), (-1, "")), (row.get("body_length", 0), fn))
        for n in names:
            part[_key(n)].append(fn)
        first[_key(title).split(" ")[0]].append(fn)
        for n in {_loose(k) for k in own[fn]}:
            loose[n].append(fn)
    def find(name: str, self_fn: str) -> str | tuple | None:
        if name.endswith("article"):
            at = place.get(self_fn, 0) + (1 if name.startswith("following") else -1)
            return order[at] if self_fn in place and 0 <= at < len(order) else None
        if m := _NUMBER.search(name):
            part = re.sub(r"§\s?", "§ ", m["n"])
            for title in own.get(self_fn, ()):
                part = _MISNUMBERED.get((title, name), part)
            name = name[:m.start()]
            if name in ("", "No.") or _key(name) in own.get(self_fn, ()):
                return self_fn, part
            fn = article(name, self_fn)
            # of namesakes in the dictionary, the one with numbers: the longest
            fn = numbered.get(_key(name), (0, fn))[1] if fn in whole.get(_key(name), ()) else fn
            return (fn, part) if fn else None
        return article(name, self_fn)

    def article(name: str, self_fn: str) -> str | None:
        words = name.split()
        for table in (whole, part):
            for n in range(len(words), 0, -1):
                got = [fn for fn in table.get(_key(" ".join(words[:n])), ()) if fn != self_fn]
                if got:
                    return got[0]                # the dictionary's before the Supplement's
        if _key(name) in own.get(self_fn, ()):
            return None                          # this very article: no look-alike of it
        for got in (first.get(_key(name), ()), loose.get(_loose(_key(name)), ())):
            got = [fn for fn in got if fn != self_fn]
            if len(got) == 1:
                return got[0]
        filed = _FILED_KEYS.get(_key(name))
        got = [fn for table in (whole, part, first) for fn in table.get(filed, ()) if fn != self_fn]
        return got[0] if got else None
    return find


#: The dictionary's articles whose name the Supplement spells otherwise.
_CONTINUED = {"Ænobarbus": "Ahenobarbus", "Æmilia": "Æmilia Gens", "Actorius": "Actorius Naso",
              "Agathotycus": "Agathotychus"}


def companions(rows: list) -> dict[str, tuple[str, str]]:
    """The dictionary's article and the Supplement's of the same name, each
    linked to the other in a line under its heading (user, 2026-12-25)."""
    continued = {_key(a): _key(b) for a, b in _CONTINUED.items()}
    supplement, other, main, more = {}, {}, defaultdict(list), {}
    for row in sorted(rows, key=lambda r: r["filename"]):
        keys = [_key(n) for n in _names(row["title"])[1:]]
        if _in_supplement(row):
            supplement.setdefault(_key(row["title"]), row["filename"])
            more[row["filename"]] = _key(_names(row["title"])[0])       # "C. Aculeo": Aculeo
            for i, k in enumerate(keys):         # its first name, or for a mere pointer any
                other.setdefault(k, (row["filename"], i == 0))
        else:
            main[_key(row["title"])].append(row)
    out, back = {}, {}
    for key, same in main.items():
        # of namesakes, the one that only points there; else the longest
        row = min(same, key=lambda r: (r.get("body_length", 0) > 2, -r.get("body_length", 0)))
        names = [continued.get(k, k) for k in (key, *map(_key, _names(row["title"])[1:]))]
        fn = next((supplement[k] for k in names if k in supplement), None)
        if fn is None and key in other and (other[key][1] or row.get("body_length", 0) <= 2):
            fn = other[key][0]
        if fn:
            out[row["filename"]] = ("See Supplement", fn)
            exact = supplement.get(key) == fn
            if fn not in back or exact:
                back[fn] = row["filename"]
    for fn, key in more.items():
        if fn not in back and key in main:
            back[fn] = main[key][0]["filename"]
    out |= {fn: ("See main article", to) for fn, to in back.items()}
    return out
