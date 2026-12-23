# anthon-edition

Charles Anthon's *Classical Dictionary* (New York: Harper & Brothers, 1841, from
the fourth edition's stereotype plates) as a faithful digital edition,
transcribed from its scans and built by [wikikit](https://github.com/ahaspel/wikikit).

This repository is the BOOK: its profile (`src/anthon`), its data and its own
tools.  The engine lives in wikikit.  Sister projects:
[britannica-edition](https://github.com/ahaspel/britannica-edition) and
[century-edition](https://github.com/ahaspel/century-edition).

**Source:** the University of Toronto's copy on the Internet Archive
([classicaldiction00anthuoft](https://archive.org/details/classicaldiction00anthuoft)).

**Status:** being transcribed and proofread.  Each page is transcribed by a
vision model into standard Wikisource markup, then proofread against its scan
by a person, at the [proofreading desk](https://ahaspel.github.io/anthon-edition/).
A page no one has proofread yet says so: its `pagequality` level is 1, or 2
where some of its text is missing.

## Setup

wikikit is a local editable checkout beside this one (`../wikikit`).  Then:

    uv sync
