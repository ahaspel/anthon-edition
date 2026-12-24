"""anthon.references: the names after ''Vid.'', and the articles they mean."""
import pytest

from anthon.references import cite_index, cited_names, companions

VID = "«I»Vid.«/I»"


@pytest.mark.parametrize("run, names", [
    (" Leda.) The earliest exploit", ["Leda"]),
    (" Achaia and Græcia, especially the latter article.)", ["Achaia", "Græcia"]),
    (" Romulus, and Roma.)", ["Romulus", "Roma"]),
    (" Jason, II.)", ["Jason"]),
    (" Brutus I.) The young", ["Brutus I"]),
    (", Cæsarea ad Argæum.", ["Cæsarea ad Argæum"]),
    (" remarks under the article Troja, “Topography”", ["Troja"]),
    (" the account of Hanno’s voyage under the article Africa.)", ["Africa"]),
    (" remarks at the close of that article.)", []),
    (" Hercules, where a full account is given.)", ["Hercules"]),
])
def test_the_names_after_vid(run, names):
    text = "son of Mars. (" + VID + run
    assert [text[a:b] for a, b in cited_names(text)] == names


def test_only_after_vid():
    assert cited_names("Leda «I»Liv.«/I» Leda.") == []


ROWS = [{"filename": f, "title": t, "ws_page_start": p} for f, t, p in (
    ("a", "Leda", 700), ("b", "Crotōna or Croto", 400), ("c", "Castor and Pollux", 332),
    ("d", "Argos", 180), ("e", "Argos", 1430), ("f", "C. Aculeo", 25), ("g", "Danăus", 410), ("h", "Numa Pompilĭus", 923), ("i", "Adrumētum", 38))]


def test_what_a_cited_name_means():
    find = cite_index(ROWS)
    assert find("Leda", "d") == "a" and find("Croto", "d") == "b" and find("Pollux", "a") == "c"
    assert find("Aculeo", "a") == "f" and find("Danaüs", "a") == "g" and find("Leda II", "d") == "a"
    assert find("Argos", "a") == "d"                    # the dictionary's
    assert find("Supplement", "d") == "e" and find("Supplement", "a") is None
    assert find("Numa", "a") == "h" and find("Hadrumetum", "a") == "i"
    assert find("Leda", "a") is None and find("Boeckh", "a") is None


def test_an_article_and_its_supplement_know_each_other():
    pairs = companions(ROWS)
    assert {k: v[1] for k, v in pairs.items()} == {"d": "e", "e": "d"}
