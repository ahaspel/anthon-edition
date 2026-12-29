---
license: cc-by-sa-4.0
language:
- en
- grc
- la
pretty_name: "Anthon's Classical Dictionary, Fourth Edition — Full Text with Cross-References"
size_categories:
- 1K<n<10K
tags:
- classics
- ancient-history
- mythology
- dictionary
- encyclopedia
- reference
- knowledge-graph
- rag
task_categories:
- text-retrieval
- question-answering
- text-generation
configs:
- config_name: articles
  default: true
  data_files:
  - split: train
    path: articles.jsonl
- config_name: xref_edges
  data_files:
  - split: train
    path: xref_edges.jsonl
---

# Anthon's Classical Dictionary, Fourth Edition

The complete text of Charles Anthon's *A Classical Dictionary* (New York: Harper & Brothers):
the geography, history, biography, mythology and fine arts of the Greeks and Romans, in
{{ARTICLES}} articles and about 1.9 million words. The Supplement and Abraham B. Conger's essay
on ancient measures, weights and moneys, with its tables, are included. Nothing is abridged or
modernized.

Rendered from [classicaldictionary.org](https://classicaldictionary.org), where every article can
be read beside a scan of its printed page.
**Corpus build: {{GENERATED}}.** Exact counts and per-file SHA-256 checksums are in `manifest.json`.

## What's in the bundle

| file | what it is |
|---|---|
| `articles.jsonl` | one record per article: the text as Markdown, plus metadata, numbered parts and resolved cross-references |
| `xref_edges.jsonl` | the cross-reference graph: one `{from, to, display}` edge per resolved reference (*Vid.* and the like) |
| `manifest.json` | version, exact counts, and SHA-256 checksums |
| `schema.json` | the JSON Schema for an `articles.jsonl` record |
| `LICENSE` | terms (CC BY-SA 4.0) and attribution |

## Loading

```python
from datasets import load_dataset
articles = load_dataset("classicaldictionary/anthon", split="train")            # the default
edges    = load_dataset("classicaldictionary/anthon", "xref_edges", split="train")
```

An article's `id` is also its address: `https://classicaldictionary.org/article/<id>`. Page
numbers are the ones the book prints, so they are strings: eight pages were added to the plates
with starred numbers (`89*` to `96*`). Anthon's Supplement is read into the articles it continues,
under the heading "Supplement"; `also_printed` gives its pages. `sections` lists an article's numbered parts, where one
heading covers several people or places of the name (I., II., III. …). `known_as` gives the
familiar names of some 400 subjects the book heads otherwise (*Horace* for Horatius, *Livy* for the
fourth Livius); this edition added them, and they are not in the book.

## The text

Headings keep the quantity marks the book prints over its vowels (*Helĕna*), and Greek is
polytonic Unicode. The text was transcribed by machine from the University of Toronto's copy, scanned by the
[Internet Archive](https://archive.org/details/classicaldiction00anthuoft), and checked against a
second, independent machine reading; where the two seriously disagreed the scan was consulted.
Letters and stops worn off the printing plates are restored. Anthon's misprints are left as they
stand, except for a few words printed twice. More at
[classicaldictionary.org/about](https://classicaldictionary.org/about.html).

## Content note

This is a dictionary of the 1840s. Its etymologies, its ethnography and much of its archæology are
long out of date, and some of its judgments are of its time. It is distributed as a historical
document, not a current reference.

## License & attribution

Released under **CC BY-SA 4.0**. The book itself is in the public domain; the transcription, the
Markdown rendering and the resolved cross-references are this project's. Please attribute as:

> *Anthon's Classical Dictionary — classicaldictionary.org — CC BY-SA 4.0.*
