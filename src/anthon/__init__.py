"""Charles Anthon's Classical Dictionary (New York: Harper & Brothers), as a
book this engine builds.

Selected by this repository's ``book.env`` (``WIKIKIT_CORPUS=anthon:ANTHON``).

Like the Century, a book with no Wikisource transcription: its text comes
from its scans, read by our own vision model and proofread by a person.  The
text is the University of Toronto's copy (anthon.scans), a printing of the
fourth edition's stereotype plates; its title page, which that copy lacks,
is the 1852 printing of the same plates (tools/title_page.py).

One volume: the dictionary A-Z, a Supplement, and an Essay on the Measures,
Weights, and Moneys of the Greeks and Romans with its tables.
"""
from wikikit.corpora import Corpus


def _page_scan(volume: int, leaf: int):
    """`anthon.scans.scan`, imported when a transcription asks for a page."""
    from anthon.scans import scan
    return scan(volume, leaf)


def _page_scan_url(volume: int, leaf: int) -> str:
    from anthon.scans import scan_url
    return scan_url(volume, leaf)


#: The book's printing, by leaf (looked at 2026-10-07): one column for the
#: front matter and preface (1-10); two, with a rule between, from the List of
#: Works (11) through the dictionary, the Supplement and the Essay's text
#: (1462); the Essay's tables across the whole page (1463-1468: Tables I-XVIII).
#: Each page of tables divides between its three tables (looked at
#: 2026-12-24): the rows of the levelled scan where the head ends and where
#: the second and third tables begin.
FRONT, LAST = range(1, 11), 1468
#: The dedication, a few words spread down the page, is read in one look.
DEDICATION = {5: (142,)}
TABLES = {1463: (215, 1473, 3000), 1464: (210, 1860, 2860), 1465: (170, 1460, 2910),
          1466: (150, 1600, 3110), 1467: (213, 1670, 3087), 1468: (208, 1911, 3420)}


def _page_layout(volume: int, leaf: int):
    from wikikit.scan.layout import PageLayout
    if leaf in FRONT or leaf in TABLES:
        return PageLayout(columns=1, cuts=(TABLES | DEDICATION).get(leaf, ()))
    if leaf <= LAST:
        return PageLayout(columns=2)
    return PageLayout()                       # the blank leaves and the binding


ANTHON = Corpus(
    key="anthon",
    title="A Classical Dictionary",
    scan_name=lambda volume: "classicaldiction00anthuoft",
    # leaves in the scan, covers and blanks included (the archive's
    # imagecount; the zip numbers them 0001-1477 and lacks 1473, a blank)
    pages={1: 1477},
    raw_dir="anthon",
    derived_dir="data/derived",
    images_dir="data/images",
    # The site: beside the Century's, under a path of the author's own host,
    # so every address the engine writes starts with /anthon (`Corpus.root`).
    site="https://reference.aaronhaspel.com/anthon",
    # What the transcriber is told about this book: its pages in its own words.
    data_files=frozenset({"templates/scan_page.md"}),
    # Every page is transcribed from its scan.
    page_scan=_page_scan,
    page_scan_url=_page_scan_url,
    # Its layout, page by page, as the book prints it.
    page_layout=_page_layout,
    # The book prints its quotation marks and apostrophes curly, as the
    # Century and EB1911 do (user, 2026-10-18: "the same handling"): set curly
    # as each page is read, and any straight pair a proofreader types set
    # curly in the edition.
    curly_quotes=True,
    curly_readings=True,
)
