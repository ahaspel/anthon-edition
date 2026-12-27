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
from wikikit.corpora import Corpus, Transcriber

from anthon.boundaries import article_starts
from wikikit.xrefs.cues import before
from anthon.references import article_parts, cite_index, cited_names, companions
from anthon.rules import worn_type
from anthon.titles import article_end, title_end, title_qualifier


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


def printed_page(leaf: int) -> str | None:
    """The page number the book prints on a leaf, or None where it numbers
    none.  Read from the feet of the scans (2026-12-24): the numbering is not
    one count, for eight pages were added to the plates with starred numbers,
    89*-92* before page 89 and 93*-96* before page 93."""
    if 7 <= leaf <= 10:
        return ("v", "vi", "vii", "viii")[leaf - 7]           # the Preface
    if 11 <= leaf <= 17:
        return str(leaf - 10)                                 # the List of Works
    if 19 <= leaf <= 98:
        return str(leaf - 10)
    if 99 <= leaf <= 102:
        return f"{leaf - 10}*"
    if 103 <= leaf <= 106:
        return str(leaf - 14)
    if 107 <= leaf <= 110:
        return f"{leaf - 14}*"
    if 111 <= leaf <= LAST and leaf not in (1454, 1456):      # blank leaves; 1426 is counted
        return str(leaf - 18)
    return None


def _page_layout(volume: int, leaf: int):
    from wikikit.scan.layout import PageLayout
    if leaf in FRONT or leaf in TABLES:
        return PageLayout(columns=1, cuts=(TABLES | DEDICATION).get(leaf, ()))
    if leaf <= LAST:
        return PageLayout(columns=2)
    return PageLayout()                       # the blank leaves and the binding


def _ancillary():
    from anthon.front_matter import ancillary
    return ancillary()


ANTHON = Corpus(
    key="anthon",
    title="A Classical Dictionary",
    author="Charles Anthon",
    scan_name=lambda volume: "classicaldiction00anthuoft",
    # leaves in the scan, covers and blanks included (the archive's
    # imagecount; the zip numbers them 0001-1477 and lacks 1473, a blank)
    pages={1: 1477},
    raw_dir="anthon",
    derived_dir="data/derived",
    images_dir="data/images",
    # The site: a domain of its own (user, 2026-12-24).
    site="https://classicaldictionary.org",
    work_name="Anthon’s Classical Dictionary",
    edition_label="Fourth Edition",
    monogram="A",
    site_dir="site",
    text_rules=(worn_type,),  # the stops worn from the plates, the printer's loose spaces
    text_face='"Gentium Plus", Georgia',  # its files and face.css are in site/
    search_index="anthon",
    # Public: it can search this one index and do nothing else.
    search_key="117f55849b11e774bdde5aa02d47a5b5b98d07722ef16e2397d6782fc5461847",
    # No analytics site; the book names no contributors.
    analytics_code="",
    volume_scans_url="https://archive.org/details/classicaldiction00anthuoft",
    contributor_example="",
    # What the transcriber is told about this book: its pages in its own words.
    data_files=frozenset({
        "templates/scan_page.md", "hyphen_map.json", "known_as.json",
        # its downloads (tools/derivatives.sh): the words are the book's
        "templates/dataset_card.md", "templates/dataset_schema.json", "templates/license.txt",
        "templates/tei_source.xml", "templates/tei_corpus_source.xml", "templates/tei_readme.md",
        "tei_odd.xml", "epub_cover.jpg", "epub_cover_volume.jpg", "mdx_sample.json", "mdx_phrases.json",
        "templates/mdx_description.html", "templates/mdx_about.html",
        "templates/mdx_help_sample.html", "templates/mdx_description_sample.html",
    }),
    # The names its downloads wear.
    slug="anthon",
    short_name="Anthon",
    file_stem="Anthon",
    key_prefix="ANTHON:",
    urn="urn:classicaldictionary.org",
    source_url="https://archive.org/details/classicaldiction00anthuoft",
    search_name="Anthon title search",
    dataset_name="anthon-classical-dictionary",
    concept_doi="10.5281/zenodo.25642568",      # docs/zenodo_deposit.md
    dataset_repo="classicaldictionary/anthon",
    search_example="labyrinth minotaur",
    subtitle="The Geography, History, Biography, Mythology and Fine Arts of the Greeks and Romans",
    years="Fourth Edition, New York: Harper & Brothers",
    article_volumes=1,
    cover_volumes=frozenset({1}),
    sample_letter="H",               # the free sample: Homer, Hercules, Hannibal, Herodotus
    ancillary=_ancillary,
    transcriber=Transcriber(
        "transcription", "classicaldictionary.org",
        "Transcribed from the page scans, by machine, and checked against a second machine "
        "reading; encoded by {host}."),
    # Where articles start: a paragraph opening with a title-word in small
    # capitals (anthon/boundaries.py); from the dictionary's first leaf through
    # the Essay's last table.
    article_starts=article_starts,
    article_pages={1: (19, LAST)},
    # What they are called and where they end (anthon/titles.py).  Proofreading
    # corrects titles, and no address may move with them.
    title_end=title_end,
    title_qualifier=title_qualifier,
    article_end=article_end,
    addresses_by_place=True,
    # Its cross-references, "(''Vid.'' Leda.)" (anthon/references.py).  Its "see"
    # and "compare" cite authors ("see Fabricius"), so neither is listed.
    reference_cues=before("(q.v.)"),
    cited_names=cited_names,
    cite_index=cite_index,
    article_parts=article_parts,
    parts_apart=True,                # the eight called Achilles, each on a line (user, 2026-12-26)
    dash_paragraphs=True,            # its paragraphs are run on, a dash between (user, 2026-12-26)
    companions=companions,
    transcription_notice=False,  # the introduction says how the text was made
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
