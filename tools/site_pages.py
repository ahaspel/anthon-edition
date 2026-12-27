"""The site's own pages: home, ancillary, the introduction, the Preface and the List of Works
-> site/*.html.  The printed text comes from our transcription through the
engine's one pipeline, so a page corrected at the desk is corrected here.

    uv run python tools/site_pages.py       # part of tools/build_all.sh

The editor's introduction is docs/about.txt, in the markup of
`wikikit.site.prose`; the home
page HOME, below, and the Download page's words in DOWNLOAD: edit them THERE, never in the pages this writes.
"""
import html
import json
import re
from pathlib import Path

from anthon import ANTHON
from anthon.boundaries import ESSAY_LEAF
from wikikit.link_resolver import LinkResolver
from wikikit.render.ancillary import footnotes_html, render_pages
from wikikit.render.inline import _article_url
from wikikit.site import prose
from wikikit.source_pages import load_pages

DEDICATION, PREFACE, WORKS = range(5, 6), range(7, 11), range(11, 18)

INTRODUCTION = Path("docs/about.txt")

STYLE = """
    :root { --bg: #f5f1eb; --panel: #fdfcf9; --text: #2c2416; --muted: #6b5e4f;
            --border: #d4cab8; --link: #7b3f00; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: "Gentium Plus", Georgia, "Times New Roman", serif; background: var(--bg);
           color: var(--text); line-height: 1.6; }
    a { color: var(--link); text-decoration: none; }
    a:hover { text-decoration: underline; }
"""
#: The ancillary page's: a box to each piece, as Britannica's.
ANCILLARY_STYLE = """
    .intro { color: var(--muted); margin: 4px 0 20px; }
    .item { border: 1px solid var(--border); border-radius: 2px; padding: 16px 22px; margin-bottom: 16px; }
    .item h2 { margin: 0 0 6px; }
    .item p { margin: 0 0 10px; }
    .item-links { font-size: 0.95rem; }
    .item-links a { margin-right: 18px; }
"""
#: The About page's: wider, its headings in the margin, as Britannica's.
ABOUT_STYLE = """
    body .page { max-width: 960px; }
    .body { margin-right: 160px; font-size: 1.08rem; line-height: 1.7; }
    .body p { position: relative; margin: 0 0 0.5em; text-indent: 1.5em; }
    .body p:first-child { text-indent: 0; }
    .body p:first-child::first-letter { font-size: 3.2em; float: left; line-height: 0.8;
      margin: 0.05em 2px 0 0; color: #5c4a32; }
    .shoulder-heading { position: absolute; right: -170px; width: 150px; font-size: 0.75rem;
      font-style: italic; color: #8b7355; line-height: 1.4; text-indent: 0; }
    .toc { background: var(--bg); border: 1px solid var(--border); border-radius: 8px;
      padding: 12px 16px; margin: 12px 0 20px; font-size: 0.9rem; }
    .toc ol { margin: 0; padding-left: 20px; columns: 2; column-gap: 24px; }
    .toc a { color: var(--text); }
    @media (max-width: 900px) { .body { margin-right: 0; }
      .shoulder-heading { position: static; display: block; width: auto; margin: 0.5em 0 0.2em;
        font-weight: 600; color: var(--text); } }
"""
#: Where the book is sold.
SHOP = "https://payhip.com/b/R6zwU"
DOWNLOAD_STYLE = """
    .dl { border-top: 1px solid var(--border); padding: 12px 0; }
    .dl p { margin: 2px 0 0; }
    .dl .name { font-size: 1.08rem; }
    .dl .meta { margin-left: 10px; }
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
    .dedication { font-size: 0.85rem; max-width: 34em; margin: 0 auto 28px; }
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
      <a href="/ancillary.html">Ancillary</a>
      <a href="/download.html">Download</a>
    </div>
    <div class="card">
[[body]]
    </div>[[foot]]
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
    <a href="/ancillary.html">Ancillary</a>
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
      each beside its printed page. The text has been <a href="/about.html">checked against the scans</a>.</div>
    <!-- imprint -->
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
    parts.setdefault("foot", "")
    return re.sub(r"\[\[(\w+)\]\]", lambda m: parts[m[1]], template)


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
    return (f'      <h1>{title}</h1>\n      <p class="meta">{note} &middot; '
            f'<a href="{scans(leaves, title)}">See the scans</a></p>\n'
            f'      <div class="print {kind}">{printed(leaves)}</div>')


def item(title: str, says: str, *links: tuple[str, str]) -> str:
    row = "\n        ".join(f'<a href="{to}">{words} &rarr;</a>' for words, to in links)
    return f'''      <div class="item">
        <h2>{title}</h2>
        <p>{says}</p>
        <div class="item-links">
        {row}
        </div>
      </div>'''


def about_page() -> str:
    """The editor's introduction."""
    resolver = LinkResolver()

    def article(name: str, paragraph: str):
        hit = resolver.resolve_reference(name, prose=paragraph)
        return hit and (_article_url(hit[0]), hit[1])

    p = prose.render(INTRODUCTION.read_text(encoding="utf-8"), article, frozenset({"AARON HASPEL"}))
    for name, title in p.links:
        print(f"    linked: {name} -> {title}")
    for name in p.unlinked:
        print(f"    NO ARTICLE for {{{{{name}}}}}")
    toc = "".join(f'<li><a href="#{slug}">{html.escape(words)}</a></li>' for slug, words in p.headings)
    return ("<h1>About this edition</h1>\n"
            + (f'<div class="toc"><ol>{toc}</ol></div>\n' if toc else "")
            + f'<div class="body">{p.html}</div>')


def offer(name: str, to: str | None, meta: str, says: str) -> str:
    title = f'<a href="{to}">{name}</a>' if to else name
    return (f'      <div class="dl"><span class="name">{title}</span><span class="meta">{meta}</span>\n'
            f'        <p>{says}</p></div>')


def download_page(articles: int) -> str:
    def size(part: str) -> str:
        return f"{ANTHON.derived(f'anthon-{part}.tar.gz').stat().st_size / 1e6:.1f} MB"

    doi = ANTHON.concept_doi
    cite = f' To cite it: <a href="https://doi.org/{doi}">doi.org/{doi}</a>.' if doi else ""
    return "\n".join((
        "      <h1>Download</h1>",
        "      <p>The dictionary can be had in several forms: the book for a modest price, the data free.</p>",
        "      <h2>The book</h2>",
        offer("The complete edition", SHOP, "EPUB and GoldenDict dictionary, $14.95" + ("" if SHOP else "; coming shortly"),
              f"All {articles:,} articles, the Supplement and the essay on measures, weights and moneys, in one "
              "DRM-free e-book, cross-linked throughout, with search by title and full text that needs no connection. "
              "With it comes the same text as an MDX dictionary, for "
              '<a href="https://github.com/xiaoyifang/goldendict-ng">GoldenDict-ng</a>, the free dictionary reader. '
              "Corrected editions are free to purchasers."),
        offer("Free sample: the letter H", "/download/anthon-sample.epub",
              f"EPUB, {Path('epub/anthon-sample.epub').stat().st_size / 1e6:.1f} MB",
              "Homer, Hercules, Hannibal, Herodotus and two hundred others, with the same search and the same "
              "front matter as the complete edition. References to articles outside the letter open on this site."),
        "      <h2>The data</h2>",
        "      <p>The complete text, under <a href=\"https://creativecommons.org/licenses/by-sa/4.0/\">CC BY-SA 4.0</a>.</p>",
        offer("Dataset", "/download/anthon-corpus.tar.gz", f"tar.gz, {size('corpus')}",
              "Each article as one JSON record, its text in Markdown, with its numbered parts and "
              "cross-references, and the cross-references again as a graph. Also on "
              f'<a href="https://huggingface.co/datasets/{ANTHON.dataset_repo}">HuggingFace</a>.'),
        offer("TEI edition", "/download/anthon-tei.tar.gz", f"tar.gz, {size('tei')}",
              "The scholarly encoding: one TEI P5 document for each article, every one valid against the TEI "
              f"Consortium&rsquo;s own schema.{cite}")))


def main() -> None:
    rows = json.loads(ANTHON.derived("articles/index.json").read_text(encoding="utf-8"))
    row = next(r for r in rows if r["ws_page_start"] == ESSAY_LEAF)
    essay = row["filename"].removesuffix(".json")
    essay_leaves = range(row["ws_page_start"], row["ws_page_end"] + 1)
    write("home.html", set_in(HOME, style=STYLE, count=f"{len(rows):,}",
                              key=json.dumps(ANTHON.search_key)))
    write("preface.html", set_in(PAGE, style=STYLE, title="Preface",
          body=f'<div class="print dedication">{printed(DEDICATION)}</div>\n'
          + section("Preface", PREFACE, "preface", "Pages v&ndash;viii")))
    write("works.html", set_in(PAGE, style=STYLE, title="List of Works",
          body=section("List of Works", WORKS, "works", "Pages 1&ndash;7")))
    write("ancillary.html", set_in(PAGE, style=STYLE + ANCILLARY_STYLE, title="Ancillary", body="\n".join((
        """      <h1>Ancillary</h1>
      <p class="intro">What the book holds besides its articles, and an introduction to this edition.</p>""",
        item("About this edition", "The digital editor&rsquo;s introduction, and how the text was made.",
             ("Read", "/about.html")),
        item("Preface", "Anthon&rsquo;s own preface to the dictionary, with his dedication.",
             ("Read", "/preface.html"), ("View source scans", scans(range(DEDICATION[0], PREFACE[-1] + 1), "Preface"))),
        item("List of Works", "The books from Anthon&rsquo;s own library, the classics themselves aside, that he consulted for this edition.",
             ("Read", "/works.html"), ("View source scans", scans(WORKS, "List of Works"))),
        item("Measures, Weights and Moneys",
             "Abraham B. Conger&rsquo;s essay on the measures, weights and moneys of the Greeks and Romans, with its tables.",
             ("Read", f"/article/{essay}"), ("View source scans", scans(essay_leaves, "Essay")))))))
    write("about.html", set_in(PAGE, style=STYLE + ABOUT_STYLE, title="About this edition",
                               foot="\n    <!-- imprint -->",
                               body=about_page()))
    write("download.html", set_in(PAGE, style=STYLE + DOWNLOAD_STYLE, title="Download",
                                  body=download_page(len(rows))))


if __name__ == "__main__":
    main()
