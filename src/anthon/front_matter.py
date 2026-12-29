"""The Anthon's pages beyond its articles, for its EPUB and its dictionary: the
editor's introduction and Anthon's Preface and List of Works, as the site shows
them (tools/site_pages.py writes the pages; run it first)."""
from pathlib import Path

from wikikit.corpora import book_root
from wikikit.epub.front_matter import Ancillary, _extract

SITE = Path(book_root()) / "site"
#: (page in the book, title, page on the site, the div that holds its text)
PAGES = (("introduction.xhtml", "About This Edition", "about.html", "body"),
         ("dedication.xhtml", "Dedication", "preface.html", "dedication"),
         ("preface.xhtml", "Preface", "preface.html", "preface"),
         ("works.xhtml", "List of Works", "works.html", "works"))


#: What the introduction says of the site, as a book must say it: the book has no Scan button.
ONLY_ON_THE_SITE = (
    ("The reader may check for himself by employing the Scan button beside every article, which shows "
     "the printed page next to the text.",
     'The reader may check for himself at <a href="https://classicaldictionary.org">classicaldictionary.org</a>, '
     "where a Scan button beside every article shows the printed page next to the text."),)


def for_the_book(page: str) -> str:
    """The introduction with each remark on the site's own features reworded; a
    remark no longer there is an error, for its new wording needs the same."""
    for says, instead in ONLY_ON_THE_SITE:
        if page.count(says) != 1:
            raise ValueError(f"about.html no longer says: {says}")
        page = page.replace(says, instead)
    return page


def ancillary() -> Ancillary:
    front = [(name, title, f"<h1>{title}</h1>" + (for_the_book if page == "about.html" else str)(_extract(SITE / page, div)))
             for name, title, page, div in PAGES]
    return Ancillary(front=front, sources=sorted({SITE / page for _, _, page, _ in PAGES}))
