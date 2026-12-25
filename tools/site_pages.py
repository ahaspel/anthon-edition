"""The site's own pages: home, front matter, the Preface and the List of Works
-> site/*.html.  The printed text comes from our transcription through the
engine's one pipeline, so a page corrected at the desk is corrected here.

    uv run python tools/site_pages.py       # part of tools/build_all.sh

The prose about this edition is ABOUT and HOME below: edit it HERE, never in
the pages this writes.
"""
import html
import json
import re
from pathlib import Path

from anthon import ANTHON
from anthon.boundaries import ESSAY_LEAF
from wikikit.render.ancillary import footnotes_html, render_pages
from wikikit.source_pages import load_pages

DEDICATION, PREFACE, WORKS = range(5, 6), range(7, 11), range(11, 18)

ABOUT = """
<p>This is Charles Anthon&rsquo;s <em>Classical Dictionary</em> in its fourth edition: the
geography, history, biography, mythology and fine arts of the Greeks and Romans, in one volume,
with the Supplement he added in 1843 and Abraham B. Conger&rsquo;s essay on ancient measures,
weights and moneys. Nothing is abridged or modernized.</p>
<p>The text was read by machine from the University of Toronto&rsquo;s copy, scanned by the
<a href="https://archive.org/details/classicaldiction00anthuoft">Internet Archive</a>. A second
program then read every page independently, and the places where the two seriously disagreed were
settled on the scans. Of the lesser disagreements a random sample was checked, and every one was the
second program&rsquo;s mistake; by that test fewer than one word in two thousand is wrong, and
probably far fewer. The Greek, which the second program could not read, was sampled separately,
and no error was found. {proofread} of the {pages} printed pages have also been proofread by hand. The
<em>Scan</em> button beside every article shows the printed page next to the text.</p>
<p>Full stops, commas and letters that had worn off the printing plates have been restored, and the
spacing around punctuation made regular. Anthon&rsquo;s own misprints are left as they stand.</p>
<p>That copy has lost its title page. The one on the home page is from an 1852 printing of the same
plates, in the Library of Congress.</p>
<p>The Supplement runs only from Abas to Alexias. Anthon drew it from the opening numbers of two
works then coming out in parts, the new <em>Classical Dictionary</em> in London and Pauly&rsquo;s
<em>Real-Encyclop&auml;die</em>, and they had got no further. An article with an addition there
links to it.</p>
"""

STYLE = """
    :root { --bg: #f5f1eb; --panel: #fdfcf9; --text: #2c2416; --muted: #6b5e4f;
            --border: #d4cab8; --link: #7b3f00; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Gentium Plus", Georgia, "Times New Roman", serif; background: var(--bg);
           color: var(--text); line-height: 1.6; }
    a { color: var(--link); text-decoration: none; }
    a:hover { text-decoration: underline; }
"""
PAGE = """<!DOCTYPE html>
<html lang="en">
<!-- Written by tools/site_pages.py: edit that, not this. -->
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>[[title]] &middot; Anthon&rsquo;s Classical Dictionary</title>
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/face.css">
  <style>[[style]]
    .page { max-width: 760px; margin: 0 auto; padding: 24px 16px; }
    .card { background: var(--panel); border: 1px solid var(--border); border-radius: 2px;
            padding: 20px 32px; margin-bottom: 20px; }
    .top { display: flex; flex-wrap: wrap; gap: 8px 18px; align-items: baseline; padding: 14px 32px; }
    .top .name { flex: 1; font-style: italic; font-size: 1.15rem; }
    .meta { color: var(--muted); font-size: 0.9rem; font-style: italic; }
    h1 { margin: 0 0 4px; font-size: 1.7rem; font-variant: small-caps; letter-spacing: 0.05em; }
    h2 { margin: 28px 0 6px; font-size: 1.2rem; font-variant: small-caps; letter-spacing: 0.05em; }
    .print p { margin: 0; text-indent: 1.5em; }
    .print .centered, .print .centered p { text-align: center; text-indent: 0; margin: 0.7em 0; }
    .print .small-caps { font-variant: small-caps; }
    .dedication { font-size: 0.85rem; max-width: 34em; margin: 0 auto; }
    .works p { text-indent: -1.5em; padding-left: 1.5em; margin-bottom: 0.25em; }
    .works .centered, .works .centered p { padding-left: 0; }
    .page-marker { display: none; }
  </style>
</head>
<body>
  <div class="page">
    <div class="card top">
      <a class="name" href="/home.html">Anthon&rsquo;s Classical Dictionary</a>
      <a href="/index.html">Articles</a>
      <a href="/ancillary.html">Front matter</a>
      <a href="/download.html">Download</a>
    </div>
    <div class="card">
[[body]]
    </div>
  </div>
</body>
</html>
"""
HOME = """<!DOCTYPE html>
<html lang="en">
<!-- Written by tools/site_pages.py: edit that, not this. -->
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Anthon&rsquo;s Classical Dictionary</title>
  <meta name="description" content="Charles Anthon&rsquo;s Classical Dictionary, fourth edition: the names of the Greek and Roman world, searchable and cross-referenced, each article beside its printed page." />
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/face.css">
  <script src="/article-urls.js"></script>
  <script src="/search-api.js"></script>
  <script src="/typeahead.js"></script>
  <style>[[style]]
    nav { display: flex; flex-wrap: wrap; gap: 14px 28px; align-items: center; justify-content: center;
          padding: 14px 24px; font-size: 0.95rem; }
    form { position: relative; width: 280px; margin: 0; }
    input { width: 100%; padding: 6px 10px; border: 1px solid var(--border); border-radius: 3px;
            font-family: inherit; font-size: 0.9rem; background: var(--panel); color: var(--text); }
    #search-typeahead { display: none; position: absolute; top: 100%; right: 0; width: 360px;
      max-width: 90vw; margin: 4px 0 0; padding: 0; list-style: none; background: var(--panel);
      border: 1px solid var(--border); max-height: 70vh; overflow-y: auto; z-index: 100;
      font-size: 0.9rem; box-shadow: 0 4px 12px rgba(0,0,0,0.12); }
    #search-typeahead mark { background: #ffe033; padding: 0 2px; border-radius: 2px; color: inherit; }
    .hero { display: flex; flex-direction: column; align-items: center; padding: 10px 24px 32px; text-align: center; }
    .title { font-style: italic; font-size: 1.6rem; color: #5c4a32; }
    .subtitle { font-variant: small-caps; letter-spacing: 0.1em; color: var(--muted); }
    .divider { color: #8b7355; font-size: 1.4rem; letter-spacing: 0.3em; margin: 4px 0 8px; user-select: none; }
    .hero img { max-height: 74vh; max-width: 100%; border: 1px solid var(--border);
                box-shadow: 0 2px 12px rgba(0,0,0,0.1); }
    .caption { margin-top: 10px; max-width: 34em; font-size: 0.88rem; font-style: italic; color: var(--muted); }
    @media (max-width: 720px) { form { width: 100%; } #search-typeahead { left: 0; right: auto; width: 100%; } }
  </style>
</head>
<body>
  <nav>
    <a href="/index.html">Articles</a>
    <a href="/ancillary.html">Front matter</a>
    <a href="/download.html">Download</a>
    <form action="/index.html" method="get" role="search">
      <input id="search" type="text" name="q" placeholder="Search articles&hellip;" autocomplete="off" />
      <ul id="search-typeahead"></ul>
    </form>
  </nav>
  <div class="hero">
    <div class="title">A Classical Dictionary</div>
    <div class="subtitle">Charles Anthon &middot; Fourth Edition</div>
    <div class="divider">&#x223C;&#x25C6;&#x223C;</div>
    <img src="/title_page.jpg" alt="Title page of Anthon&rsquo;s Classical Dictionary, New York, Harper &amp; Brothers" />
    <div class="caption">[[count]] articles on the Greek and Roman world, searchable and cross-referenced,
      each beside its printed page. The text has been <a href="/ancillary.html#about">checked against the scans</a>.</div>
  </div>
  <script>
    const searchClient = createSearchClient("/search-api", [[key]]);
    initTypeahead({ inputEl: document.getElementById("search"),
                    dropdownEl: document.getElementById("search-typeahead") });
  </script>
</body>
</html>
"""


def set_in(template: str, **parts: str) -> str:
    return re.sub(r"\[\[(\w+)\]\]", lambda m: parts[m[1]], template)


def proofread(page: str) -> bool:
    return re.search(r'<pagequality level="[34]"', page) is not None


def printed(leaves: range) -> str:
    """The leaves' text as HTML, its notes after it."""
    pages = [(p.page, p.text) for p in load_pages(1, pages=leaves)[0]]
    doc = render_pages(pages, 1)
    return doc.body_html + footnotes_html(doc.footnotes)


def scans(leaves: range, label: str) -> str:
    return (f'/scans.html?vol=1&amp;start={leaves[0]}&amp;end={leaves[-1]}'
            f'&amp;label={html.escape(label.replace(" ", "+"))}')


def write(name: str, text: str) -> None:
    (Path(ANTHON.site_dir) / name).write_text(text, encoding="utf-8", newline="\n")
    print(f"  site/{name}")


def section(title: str, leaves: range, kind: str, note: str) -> str:
    read = all(proofread(p.text) for p in load_pages(1, pages=leaves)[0])
    state = "Proofread" if read else "Not yet proofread"
    return (f'      <h1>{title}</h1>\n      <p class="meta">{note} &middot; {state} &middot; '
            f'<a href="{scans(leaves, title)}">See the scans</a></p>\n'
            f'      <div class="print {kind}">{printed(leaves)}</div>')


def main() -> None:
    rows = json.loads(ANTHON.derived("articles/index.json").read_text(encoding="utf-8"))
    essay = next(r["filename"].removesuffix(".json") for r in rows if r["ws_page_start"] == ESSAY_LEAF)
    book = load_pages(1)[0]
    done = sum(proofread(p.text) for p in book)
    about = ABOUT.format(proofread=f"{done:,}", pages=f"{len(book):,}")
    write("home.html", set_in(HOME, style=STYLE, count=f"{len(rows):,}",
                              key=json.dumps(ANTHON.search_key)))
    write("preface.html", set_in(PAGE, style=STYLE, title="Preface",
          body=section("Preface", PREFACE, "preface", "Pages v&ndash;viii")))
    write("works.html", set_in(PAGE, style=STYLE, title="List of Works",
          body=section("List of Works", WORKS, "works", "Pages 1&ndash;7")))
    write("ancillary.html", set_in(PAGE, style=STYLE, title="Front matter", body=f"""
      <h1>Front matter</h1>
      <p><a href="/preface.html">Preface to the Fourth Edition</a><br>
        <a href="/works.html">List of Works</a> in the author&rsquo;s library, consulted for this edition<br>
        <a href="/article/{essay}">Essay on the Measures, Weights, and Moneys of the Greeks and Romans</a></p>
      <h2>Dedication</h2>
      <div class="print dedication">{printed(DEDICATION)}</div>
      <h2 id="about">About this edition</h2>
      {about.strip()}"""))
    write("download.html", set_in(PAGE, style=STYLE, title="Download", body="""
      <h1>Download</h1>
      <p>There is nothing to download yet. The dictionary will be offered here once more of it has been proofread.</p>"""))


if __name__ == "__main__":
    main()
