# Zenodo deposit: the TEI edition

**Status: not deposited.** The form for the first one is below. A published record
cannot be deleted and its files cannot be replaced, so fill it in once, by hand, with care.
Deposit editions, not builds.

| field | value |
|---|---|
| **File** | `data/derived/anthon-tei.tar.gz`, 5537106 bytes, md5 `28576db57c507770d6e0d2460f9049ee` |
| **Upload type** | Dataset |
| **Title** | Charles Anthon, A Classical Dictionary, Fourth Edition: a TEI-P5 edition |
| **Creator** | Haspel, Aaron; ORCID 0009-0005-2497-5739 |
| **Version** | 2026.1 |
| **Language** | English (eng) |
| **Licence** | Creative Commons Attribution-ShareAlike 4.0 International |

Anthon is not a creator: the record describes this encoding, not the book. He is in the
title, the description and the relations.

## Description

> A TEI-P5 encoding of Charles Anthon's *A Classical Dictionary*, fourth edition (New York:
> Harper & Brothers): 5,750 articles on the geography, history, biography, mythology and fine
> arts of the Greeks and Romans, with the Supplement and Abraham B. Conger's essay on ancient
> measures, weights and moneys. There is one TEI document for each article, named by a stable
> identifier that is also the article's address at classicaldictionary.org, where it can be read
> beside a scan of its printed page.
>
> Every document validates against the TEI Consortium's own tei_all schema. Small capitals,
> tables, footnotes and the numbered parts of articles are encoded as structure, and
> cross-references are links that point to the part they name. The customisation is included as
> anthon.odd.xml.
>
> The text was transcribed by machine from the University of Toronto's copy, scanned by the
> Internet Archive, and checked against a second, independent machine reading; where the two
> seriously disagreed the scan was consulted. Letters and stops worn off the printing plates are
> restored. Anthon's misprints are left as they stand, except for a few words printed twice.
>
> No entity markup is asserted: the book does not mark its persons and places, and to supply
> them would be to assert what it does not say.

## Related identifiers

| relation | identifier |
|---|---|
| is derived from | https://archive.org/details/classicaldiction00anthuoft |
| is published in | https://classicaldictionary.org |
| is variant form of | https://huggingface.co/datasets/classicaldictionary/anthon |
| is documented by | https://classicaldictionary.org/download.html |

## Keywords

TEI, TEI P5, classics, classical dictionary, Charles Anthon, ancient history, Greek mythology,
Roman history, digital edition, reference works, XML, public domain

## After publishing

Put the CONCEPT DOI (all versions) in `concept_doi` in `src/anthon/__init__.py`, run
`bash tools/derivatives.sh`, and send the site: the Download page then cites it. Record both
DOIs here, and tag the commit `tei-2026.1`.
