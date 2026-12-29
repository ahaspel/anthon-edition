# Zenodo deposit: the TEI edition

**Status: 2026.3 published 2026-12-28**, against the tag `tei-2026.3` here and wikikit's
`anthon-tei-2026.3`; 2026.2 on 2026-12-27, against the tag `tei-2026.2` here and wikikit's
`tei-2026.8`; 2026.1 on 2026-12-25. A published record cannot be deleted and its
files cannot be replaced: later editions are new versions under the same concept DOI.
Deposit editions, not builds.

| DOI | value |
|---|---|
| **concept** (all versions; the one to cite) | `10.5281/zenodo.25642568` |
| **version** 2026.1 | `10.5281/zenodo.25642569` |
| **version** 2026.2 | `10.5281/zenodo.25689776` |
| **version** 2026.3 | `10.5281/zenodo.25731094` |

All checked against the live record: one file each, 2026.3's MD5 the one below, 2026.2's `a2d39ad20e0977d11ea545da1e90f53f` (5538910 bytes). The site serves
this same file until the next deposit: do not send a rebuilt TEI without one.

2026.1 (5537106 bytes, md5 `28576db57c507770d6e0d2460f9049ee`) printed each link's target beside
its text and pointed it at an id no document had; the schema accepted both. 2026.2 mends that,
restores words cut short and drops stray quotation marks in some 50 articles, and carries the DOI.
2026.3 reads Anthon's Supplement into the articles it continues (110 of its articles into 109, so
5,640 documents for 5,750), cites both places, sets the family tree of the Aleuadæ as text, and
keeps the spans and printed lines of table cells, which the exporter had dropped.

Compare a new bundle with the last deposit before depositing it.

| field | value |
|---|---|
| **File** | `data/derived/anthon-tei.tar.gz`, 5532324 bytes, md5 `8822ad286bb0b6ce07a64cfc28a63ce8` |
| **Upload type** | Dataset |
| **Title** | Charles Anthon, A Classical Dictionary, Fourth Edition: a TEI-P5 edition |
| **Creator** | Haspel, Aaron; ORCID 0009-0005-2497-5739 |
| **Version** | 2026.3 |
| **Language** | English (eng) |
| **Licence** | Creative Commons Attribution-ShareAlike 4.0 International |

Anthon is not a creator: the record describes this encoding, not the book. He is in the
title, the description and the relations.

## Description

> A TEI-P5 encoding of Charles Anthon's A Classical Dictionary, fourth edition (New York:
> Harper & Brothers): 5,640 articles on the geography, history, biography, mythology and fine
> arts of the Greeks and Romans, with Abraham B. Conger's essay on ancient measures, weights and
> moneys. Anthon's Supplement is read into the articles it continues, under a heading of its own. There is one TEI document for each article, named by a stable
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

