"""The Anthon's own rules for its text (`Corpus.text_rules`): where its worn
plates lost a full stop, and the printer's loose spacing (the user, 2026-12-24).

A citation is set "(''Liv.'', 2, 42.)"; the plates often print "(''Liv'' , 2,
42 )", a gap where each stop was.  A reader takes that for our mistake, so the
stop is restored where the gap, or the abbreviation, shows one belongs.  A
misprint in the words themselves stays as printed, except a word set twice ("on
the the 13th"), taken out by hand on its page (the user, 2026-12-25; four).
''Vid.'' is always italic, with its stop, though the book sets it roman four
times (the user, 2026-12-25).
"""
import re

_LETTER = "A-Za-zÀ-ÿĀ-žæœÆŒ"

#: Abbreviations the book prints with a stop at least eight times for each time
#: without: before a number or another title, one without its stop has lost it.
_CITED = ("seqq Vid Plin Id Liv Strab Herod Pausan Geogr Plut Apollod Sic Cic Polyb Thucyd "
          "Ann Cæs Tacit Horat Hom Hygin Hal Sat Pind Ptol Lit Sueton Herodot Laert Max "
          "Paterc Marcell Art Epit Jud Alex Civ Epist Aristot Att Rhod Ital Diod Suet Tac "
          "Schol Aristoph Euseb Hell Curt Eustath Polit Callim Excurs Eccles Div Berol Æsch "
          "Phil Il Od Gr Rh frag Got Inscript Argent Venet Isidor Pis Tibull Vict Prolegom Nep "
          "Front Disp Col Capitol Mel Strom Cantab Heidelb Ov").split()

_RULES = tuple((re.compile(pattern), put) for pattern, put in (
    # the stop lost before a closing bracket or a comma, its gap left
    (rf"(?<=[{_LETTER}0-9])(''|) \)", r".\1)"),
    (rf"(?<=[{_LETTER}])'' ,", ".'',"),
    (r"(?<!\w)(vols?|fol|&c|i\. e|I) ,", r"\1.,"),
    (rf"(?<=[{_LETTER}])'' \. ?(?=\d)", ".'', "),
    (r"\bl\. c''(?!\.)", "l. c.''"),
    # lost from "p. 358", "vol. 2"
    (r"(?<![\w.’])(p|vols?|c|lib|cap|ch|pt|pl)(''|) (?=\d)", r"\1.\2 "),
    (rf"\b({'|'.join(_CITED)})'', (?=\d|'')", r"\1.'', "),
    (r"\b(B\. G|N\. D|H\. A)'', (?=\d)", r"\1.'', "),
    # ''Vid.'': the stop inside the italics, a comma that was one, never roman
    (r"''\(([Vv])id\.''", r"(''\1id.''"),
    (r"(?<!')''([Vv])id'',(?= [A-ZÆŒ])", r"''\1id.''"),
    (r"(?<!')''([Vv])id(?:''\.|'')(?!')", r"''\1id.''"),
    (r"(?<![\w'])([Vv])id\.(?=[ ,])", r"''\1id.''"),
    # the printer's spacing
    (r"(?<=[^\s.\d|]) ([;?!:])(?=[\s<—]|$)", r"\1"),
    (r"(?<=\d) ([;?!])(?=[\s<—]|$)", r"\1"),
    (r"“ (?=[\w'‘])", "“"),
    (r"(?<=\d–) (?=\d)", ""),
    (rf"(?<=[{_LETTER}]),(?=[{_LETTER}])", ", "),
))

_TABLE = re.compile(r"(\{\|.*?\n\|\})", re.S)


def worn_type(text: str) -> str:
    """The lost stops restored, the loose spaces closed; tables left alone."""
    parts = _TABLE.split(text)
    for i in range(0, len(parts), 2):
        for pattern, put in _RULES:
            parts[i] = pattern.sub(put, parts[i])
    return "".join(parts)
