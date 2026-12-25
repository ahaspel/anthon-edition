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


def ancillary() -> Ancillary:
    front = [(name, title, f"<h1>{title}</h1>" + _extract(SITE / page, div))
             for name, title, page, div in PAGES]
    return Ancillary(front=front, sources=sorted({SITE / page for _, _, page, _ in PAGES}))
