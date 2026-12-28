# Anthon's Classical Dictionary, Fourth Edition: a TEI P5 edition

$article_count articles, one TEI document each, named by the article's stable id, which is also
its address: $site/article/<id>

`teiCorpus.xml` is a catalogue: a TEI corpus header plus an XInclude for every member. Every
member validates on its own against the TEI Consortium's `tei_all` schema; the build fails if any
one of them does not.

## Ids are document-scoped

Each document is self-contained: it declares its own `respStmt` and its own `rendition` set, so it
can be read, validated and cited alone. `xml:id`s are therefore unique within a document and not
across the corpus (`transcription` appears once in every file, `section-ii` in every article with
a second part). Process members individually, or rewrite the ids on assembly.

`${slug}.odd.xml` is the TEI customisation: which part of TEI this edition uses and what each
rendition means.

## What is encoded

Only what the book marks. There is no `persName`, `placeName` or `date` markup: the book does not
mark its persons and places, and to supply them would be to assert, in the editor's voice, what
the book does not say.

Small capitals, centring and the like are carried with `@rendition`, declared once per document in
`tagsDecl`. The numbered parts of an article (I., II., III. …) carry anchors, and a reference that
names a part points to it. Tables and footnotes are encoded structurally. A line
printed at the edge of a table's cell is kept as the cell's `@style`: the family tree of the
Aleuadæ (`01-0123-96cacd`) is drawn with them.

Anthon's Supplement (pp. 1409 to 1435) is read into the articles it continues, each passage under
the centred heading "Supplement". The passage stands in `seg` elements with a rule at their left;
an article wholly from the Supplement has the heading alone. The `biblScope` gives both places.

## The text

The text was transcribed by machine from the University of Toronto's copy, scanned by the Internet
Archive (https://archive.org/details/classicaldiction00anthuoft), and checked against a second,
independent machine reading; where the two seriously disagreed the scan was consulted. Letters and stops worn off the
printing plates are restored. Anthon's misprints are left as they stand, except for a few words
printed twice.

## Citing this edition

    Haspel, A. (ed.) (2026). Charles Anthon, A Classical Dictionary, Fourth
    Edition: a TEI-P5 edition. $site

## Licence

CC BY-SA 4.0. The book itself is in the public domain.
