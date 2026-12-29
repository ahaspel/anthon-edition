# Charles Anthon’s *A Classical Dictionary*, Fourth Edition

[Read the edition](https://classicaldictionary.org/) · [Editor’s introduction](https://classicaldictionary.org/about.html) · [Downloads](https://classicaldictionary.org/download.html) · [Hugging Face](https://huggingface.co/datasets/classicaldictionary/anthon) · [TEI on Zenodo](https://doi.org/10.5281/zenodo.25642568)

Anthon gives eight accounts under [Achilles](https://classicaldictionary.org/article/01-0029-577ff7).
The hero of the *Iliad* comes [sixth](https://classicaldictionary.org/article/01-0029-577ff7#section-vi).
Try the **Scan** button to read the passage beside the printed page.

The published edition includes **5,640 articles**, with the Supplement read into them, and
Abraham B. Conger’s essay on ancient measures, weights and moneys.
The website, JSON dataset and TEI XML are free. The offline EPUB and
GoldenDict dictionary are sold together.

## From scans to a dictionary

We began with [the University of Toronto’s copy](https://archive.org/details/classicaldiction00anthuoft).
A vision model transcribed the pages. An independent machine reading checked
the text, and the editor sampled the Greek separately. The
[editor’s introduction](docs/about.txt) describes the corrections.

[Wikikit](https://github.com/ahaspel/wikikit) supplies the transcription
and publishing tools. This repository contains the [page transcriptions](data/supplied/),
the [book profile](src/anthon/__init__.py) and the editorial rules.

For an example, follow [Alexander](https://classicaldictionary.org/article/01-0127-577ff7)
into the Supplement, which [each article](src/anthon/supplement.py) takes up where it leaves off.
The [reference resolver](src/anthon/references.py) distinguishes a reference
to a numbered namesake from one to the general heading. Its
[tests](tests/unit/test_references.py) show how to handle other ambiguous names.

If you spot an error, please include the article URL, printed page and
the reading in the scan.

## Run a first test

Use Git, [uv](https://docs.astral.sh/uv/) and Python 3.12 or later.
Clone both repositories into the same parent directory. Skip the first
clone if you already have `wikikit` there.

```sh
git clone https://github.com/ahaspel/wikikit.git
git clone https://github.com/ahaspel/anthon-edition.git
cd anthon-edition
uv sync
uv run pytest -q tests/unit/test_references.py
```

Run commands from this directory so [book.env](book.env) selects the
correct profile. The [project configuration](pyproject.toml) installs `../wikikit` in editable mode.
The test exercises reference resolution without calling a vision model.
The transcriptions are already in this repository.

## License

The code is [MIT licensed](LICENSE). The original book is in the public domain.
The transcription, encoding and resolved references are distributed under
[CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
Please credit *Anthon’s Classical Dictionary*, classicaldictionary.org.
