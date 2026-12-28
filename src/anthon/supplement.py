"""The Supplement read into the articles it continues.

The Dictionary prints "ACHMET. ''Vid.'' Supplement." on p. 22 and Achmet on p.
1411; or numbers I-VI under ABAS and gives III on p. 1409.  Here each name is
one article (user, 2026-12-28): the Supplement's text stands where the pointer
does, under a heading and beside a line that runs as far as it does (user,
2026-12-28), with its own page numbers.

An article is joined after the export and before its links are found, so the
index, the search and every link know the one article.  The Supplement's old
address leads to it (`moved`).
"""
from __future__ import annotations

import re

from anthon.references import _ROMANS, _key, companions

HEADING = "«CTR»«SC»Supplement«/SC»«/CTR»"
#: The line at its side stands in the margin: the text keeps its edge, and the
#: page numbers theirs.
OPEN = "«DIV[style:border-left:2px solid #c9b994;margin-left:-0.9em;padding-left:0.8em]»" + HEADING
CLOSE = "«/DIV»"
_TITLE = re.compile(r"\A«TITLE:.*?«/TITLE»", re.S)
#: A numbered part: its anchor, and the number the book prints there.
_PART = re.compile(r"«ANCHOR:[^|»]*\|(?P<n>[IVX]+)»(?P=n)\.?,?\s*")
_POINTER = r"«I»[Vv]id\.«/I»\s*(?:«\w+»)*Supplement\.?(?:«/\w+»)*\.?"
_CUE = re.compile(rf"\({_POINTER}\)\.?|{_POINTER}")
#: "III., IV., V. (''Vid.'' Supplement.)": numbers with nothing under them
_LIST = re.compile(rf"(?P<first>«ANCHOR:[^»]*»)?(?P<ns>[IVX]+\.(?:,\s*[IVX]+\.)*)\s*(?P<cue>{_CUE.pattern})")
#: "the following article" is the Supplement's next, not the joined article's.
_NEIGHBOUR = re.compile(r"«LN\[cite\]:[^|«]*\barticle\|(.*?)«/LN»", re.S)
#: A family's own list, I-XXVII, under one number of the article.
_ITS_OWN_LIST = {"Albīnus"}


def _bare(title: str) -> str:
    return re.sub(r"«[^»]*»", "", title)


def _value(n: str) -> int:
    return _ROMANS.index(n)


def _parts(body: str) -> tuple[str, list[tuple[str, str]]]:
    """What stands before the first number, and [(number, text)]."""
    found = list(_PART.finditer(body))
    ends = [m.start() for m in found[1:]] + [len(body)]
    return (body[:found[0].start()] if found else body), [
        (m["n"], _trim(body[m.end():end])) for m, end in zip(found, ends)]


def _trim(text: str) -> str:
    return re.sub(r"(?:\s|—|«P»)+\Z", "", text)


def _anchor(n: str, own_list: bool = False) -> str:
    return f"«ANCHOR:supplement-{n.lower()}|Supplement {n}»" if own_list else f"«ANCHOR:{n.lower()}|{n}»"


def join(title: str, main: str, supplement: str) -> str:
    """The two bodies as one, a START and an END about each piece of the
    Supplement's text (taken out again by `placed`)."""
    head = _TITLE.match(main)[0]
    text, extra = main[len(head):], _NEIGHBOUR.sub(r"\1", supplement)
    own = _TITLE.match(extra)[0]
    extra = _trim(extra[len(own):])
    if not _trim(_CUE.sub("", text)):                       # nothing but the pointer
        return own + HEADING + START + extra + END + "«P»"
    lead, parts = _parts(extra)
    numbers = {m["n"] for m in _PART.finditer(text)} | {
        n for m in _LIST.finditer(text) for n in re.findall(r"[IVX]+", m["ns"])}
    if title in _ITS_OWN_LIST or not parts or not numbers:
        # another form of the name ("C. Aculeo", "Albīnus or Albus") is said
        named = "" if _key(_bare(own)) == _key(_bare(head)) else own[len("«TITLE:"):-len("«/TITLE»")] + ", "
        if text.startswith(HEADING):                        # a second one: the heading is there
            return head + _trim(text) + "«P»" + START + named + extra + END + "«P»"
        return head + _tidy(_whole(text, named + extra, numbers))
    pieces = {n: (lead if i == 0 else "") + t for i, (n, t) in enumerate(parts)}
    return head + _tidy(_numbered(text, pieces))


#: A heading, a number: words on no page of their own.
_SAYS_NOTHING = re.compile(re.escape(HEADING) + r"|«TITLE:.*?«/TITLE»|«[^»]*»|[IVX]+\.|[\s—]", re.S)
START, END = "\ue000", "\ue001"


def _piece(text: str, number: str = "") -> str:
    """The Supplement's text; its number too, where the dictionary says nothing
    of its own under it."""
    return f"{OPEN}{'«P»' if number else ''}{number}{START}{text}{END}{CLOSE}"


def _tidy(text: str) -> str:
    """The dash that ran one part on to the next, where a passage now divides
    them; two passages that meet are one."""
    text = re.sub(rf"(?:\s|—|«P»)*{re.escape(OPEN)}", OPEN, text)
    text = re.sub(rf"{CLOSE}(?:\s|—|«P»)*", f"{CLOSE}«P»", text)
    return text.replace(f"{CLOSE}«P»{OPEN}", "")


def _whole(text: str, extra: str, numbers: set) -> str:
    # its numbers begin again: another "III" is the Supplement's
    extra = _PART.sub(lambda m: m[0].replace(_anchor(m["n"]), _anchor(m["n"], m["n"] in numbers)), extra)
    cue = _CUE.search(text)
    if cue and cue[0][0] == "(":
        return text[:cue.start()] + _piece(extra) + text[cue.end():]
    return text + _piece(extra)                             # "for an account of whom, vid. Supplement."


def _numbered(text: str, pieces: dict[str, str]) -> str:
    def listed(m: re.Match) -> str:
        ns = [n for n in re.findall(r"[IVX]+", m["ns"]) if n in pieces]
        if not ns:
            return m[0]
        # the book numbers two of AGATHODÆMON III: the second is the Supplement's
        apart = {n for n in ns if not m["first"] and _anchor(n) in text}
        return "".join(_piece(pieces.pop(n), f"{_anchor(n, n in apart)}{n}. ") for n in ns)
    text = _LIST.sub(listed, text)
    # the parts of the article as they now stand, each with what the Supplement adds
    before = OPEN + "«P»"
    starts = [m.start() - (len(before) if text.endswith(before, 0, m.start()) else 0) for m in _PART.finditer(text)]
    out = [text[:starts[0]]] if starts else [text]
    for a, b in zip(starts, starts[1:] + [len(text)]):
        part, n = text[a:b], _PART.search(text, a)["n"]
        cue = _CUE.search(part)
        if n in pieces and cue:
            keep = "" if cue[0][0] == "(" else cue[0]
            part = part[:cue.start()] + keep + _piece(pieces.pop(n)) + part[cue.end():]
        elif n in pieces:
            part = _after(part, _piece(pieces.pop(n)))
        following = [_value(x["n"]) for x in _PART.finditer(text, b)][:1] or [len(_ROMANS)]
        for x in [x for x in pieces if _value(n) < _value(x) < following[0]]:
            part = _after(part, _piece(pieces.pop(x), f"{_anchor(x)}{x}. "))
        out.append(part)
    if pieces:                                              # numbered before any of the article's
        raise ValueError(f"no place for {', '.join(pieces)}")
    return "".join(out)


def _after(part: str, more: str) -> str:
    """`more` at the end of a part, before the dash or break that ends it."""
    kept = _trim(part)
    return kept + more + part[len(kept):]


# -- the articles ------------------------------------------------------------
def pairs(rows: list) -> tuple[list[tuple[str, list[str]]], dict[str, str]]:
    """[(article, [its Supplement articles])], and the articles that point to a
    Supplement article joined to another: {ALEUAS: ALEUADÆ}."""
    by = {r["filename"]: r for r in rows}
    links = companions(rows)
    pointing, own = {}, {}
    for fn, (words, to) in links.items():
        if words == "See Supplement":
            pointing.setdefault(to, []).append(fn)
        else:
            own[fn] = to
    joined, others = {}, {}
    for fn in sorted(own, key=lambda f: by[f].get("id", 0)):
        mains = sorted(pointing.get(fn, [own[fn]]),
                       key=lambda f: (-by[f].get("body_length", 0), by[f].get("id", 0)))
        joined.setdefault(mains[0], []).append(fn)
        others.update({m: mains[0] for m in mains[1:]})
    return list(joined.items()), others


def page_at(payload: dict, at: float):
    """The printed page at a share of an article's text."""
    span = payload.get("body_span") or 1
    return [k["page"] for k in payload["page_keys"] if k["offset"] <= at * span][-1]


def placed(body: str, main: dict, extra: list[dict], sign) -> tuple[str, list[dict]]:
    """The joined body without START and END, and its page keys: a page is
    named again wherever the text goes to the Supplement or comes back."""
    out, keys, on, inside, seen = [], [], None, False, 0
    length = {True: max(1, sum(len(x["body"]) for x in extra)), False: max(1, len(main["body"]))}
    done = {True: 0, False: 0}
    pages = {True: _pages(extra), False: _pages([main])}
    for bit in re.split(f"([{START}{END}])", body):
        if bit in (START, END):
            inside = bit == START
            continue
        if not _SAYS_NOTHING.sub("", bit):                  # the heading, a number: on no page of its own
            out.append(bit)
            seen += len(bit)
            continue
        here = done[inside] / length[inside]
        for share, page, sig in pages[inside]:
            if share <= here + 1e-9:
                now = page
        if now != on:
            keys.append({"page": now, "offset": seen, "sig": None})
            on = now
        weight = len(bit.replace(OPEN, "").removeprefix(CLOSE))     # as the page keys were measured
        end = (done[inside] + weight) / length[inside]
        for share, page, sig in pages[inside]:
            if here < share < end and page != on:
                keys.append({"page": page, "offset": seen + len(bit) - len(bit.removeprefix(CLOSE))
                             + int((share - here) * length[inside]), "sig": sig or None})
                on = page
        out.append(bit)
        done[inside] += weight
        seen += len(bit)
    text = "".join(out)
    for i, k in enumerate(keys):
        if k["sig"] is None:
            # an article opens with its page, unless a heading stands over the text
            k["sig"] = sign(text, k["offset"]) if i or HEADING in text[:k["offset"]] else ""
    return text, keys


def _pages(payloads: list[dict]) -> list[tuple[float, object, str]]:
    total, before, out = max(1, sum(len(p["body"]) for p in payloads)), 0, []
    for p in payloads:
        span = p.get("body_span") or 1
        for k in p["page_keys"]:
            out.append(((before + k["offset"] / span * len(p["body"])) / total, k["page"], k["sig"]))
        before += len(p["body"])
    return out
