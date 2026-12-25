"""anthon.references: the names after ''Vid.'', and the articles they mean."""
import pytest

from anthon.references import article_parts, cite_index, cited_names, companions

VID = "«I»Vid.«/I»"


@pytest.mark.parametrize("run, names", [
    (" Leda.) The earliest exploit", ["Leda"]),
    (" Achaia and Græcia, especially the latter article.)", ["Achaia", "Græcia"]),
    (" Romulus, and Roma.)", ["Romulus", "Roma"]),
    (" Jason, II.)", ["Jason, II"]),
    (" Brutus I.) The young", ["Brutus I"]),
    (", Cæsarea ad Argæum.", ["Cæsarea ad Argæum"]),
    (" remarks under the article Troja, “Topography”", ["Troja"]),
    (" the account of Hanno’s voyage under the article Africa.)", ["Africa"]),
    (" remarks at the close of that article.)", []),
    (" Hercules, where a full account is given.)", ["Hercules"]),
    (" No. II.)", ["No. II"]),
    (" Hellas, § 1, «I»Early History«/I»)", ["Hellas, § 1", "Early History"]),
    (", however, Allobroges.—", ["Allobroges"]),
    (" «SC»Peleus«/SC», «SC»Telamon«/SC».)", ["Peleus", "Telamon"]),
    (" «SC»Pylæ«/SC», I.", ["«SC»Pylæ«/SC», I"]),
    (" Julia lex «I»de maritandis«/I»", ["Julia lex"]),
    (" preceding article.)", ["preceding article"]),
])
def test_the_names_after_vid(run, names):
    text = "son of Mars. (" + VID + run
    assert [text[a:b] for a, b in cited_names(text)] == names


def _names(text):
    return [text[a:b] for a, b, *_ in cited_names(text)]


def test_only_after_its_cues():
    assert cited_names("Leda «I»Liv.«/I» Leda.") == []
    assert cited_names("see Fabricius, «I»Biblioth. Gr.«/I»; compare Suidas") == []
    assert _names("Consult remarks under the articles Eteocles and Polynices.") == ["Eteocles", "Polynices"]
    assert _names("the «I»Alexandri Aræ«/I», which see.") == ["Alexandri Aræ"]
    assert _names("«I»Vid. Danaus«/I», «I»Danaides«/I»") == ["Danaus", "Danaides"]
    assert _names("The article was made") == []


def test_under_a_number_the_words_mean_that_number():
    """The Supplement keeps the dictionary's numbers; "preceding article", in
    part II, is part I."""
    text = f"«TITLE:X«/TITLE»I. one.—II. two. {VID} Supplement.—III. three. {VID} preceding article."
    assert [m[2] for m in cited_names(text)] == ["Supplement, II", "No. II"]
    assert [len(m) for m in cited_names(f"a man. {VID} Supplement.")] == [2]


def _parts(body):
    return [n for _, n in article_parts(body)]


def test_the_numbered_parts():
    assert _parts("«TITLE:«SC»X«/SC»«/TITLE»(Ξ.), I. a king.—II. A town.") == ["I", "II"]
    assert _parts("«TITLE:X«/TITLE»a king.—II. A town.—III The third, by lost stop.") == ["II", "III"]
    assert _parts("«TITLE:X«/TITLE»wife of Antiochus I. (Soter)") == []            # a king's number
    assert _parts("«TITLE:X«/TITLE»IV. «SC»Severus«/SC».—VII. An Acarnanian") == ["IV", "VII"]
    assert _parts("I. a.—II. b.—II. of another list.—III. c.") == ["I", "II", "III"]
    assert _parts("«CTR»4. «I»History.«/I»«/CTR»") == ["§ 4"]
    body = "I. a king.—II. A town."
    assert [body[at:at + 2] for at, _ in article_parts(body)] == ["I.", "II"]


ROWS = [{"filename": f, "title": t, "ws_page_start": p} for f, t, p in (
    ("a", "Leda", 700), ("b", "Crotōna or Croto", 400), ("c", "Castor and Pollux", 332),
    ("d", "Argos", 180), ("e", "Argos", 1430), ("f", "C. Aculeo", 25), ("g", "Danăus", 410), ("h", "Numa Pompilĭus", 923), ("i", "Adrumētum", 38))]


def test_what_a_cited_name_means():
    find = cite_index(ROWS)
    assert find("Leda", "d") == "a" and find("Croto", "d") == "b" and find("Pollux", "a") == "c"
    assert find("Aculeo", "a") == "f" and find("Danaüs", "a") == "g"
    assert find("Argos", "a") == "d"                    # the dictionary's
    assert find("Supplement", "d") == "e" and find("Supplement", "a") is None
    assert find("Numa", "a") == "h" and find("Hadrumetum", "a") == "i"
    assert find("Leda II", "d") == find("Leda, II", "d") == ("a", "II")
    assert find("Leda II", "a") == ("a", "II") == find("No. II", "a")       # its own part
    assert find("Leda, § 1", "d") == ("a", "§ 1")
    assert find("Leda", "a") is None and find("Boeckh", "a") is None


def test_an_article_and_its_supplement_know_each_other():
    pairs = companions(ROWS)
    assert {k: v[1] for k, v in pairs.items()} == {"d": "e", "e": "d"}


def _find(*titles, first=100):
    return cite_index([{"id": i, "filename": t, "title": t, "ws_page_start": first} for i, t in enumerate(titles)])


def test_the_neighbouring_article():
    find = _find("Ammon", "Ammonii", "Zeno")
    assert find("preceding article", "Ammonii") == "Ammon" and find("following article", "Ammonii") == "Zeno"
    assert find("preceding article", "Ammon") is None


def test_a_forename_is_no_name_of_its_own():
    find = _find("Hortensĭus, Quintus", "Quintus Curtius Rufus", "Leda")
    assert find("Quintus, II", "Leda") == ("Quintus Curtius Rufus", "II")
    assert find("Hortensius", "Leda") == find("Quintus Hortensius", "Leda") == "Hortensĭus, Quintus"


def test_names_filed_otherwise_and_numbers_given_wrongly():
    find = _find("Falernus Ager", "Agrippa", "Herōdes", "Lindum", "Lindus")
    assert find("Falernum", "Agrippa") == "Falernus Ager"
    assert find("Agrippa V", "Herōdes") == ("Agrippa", "VI") and find("Agrippa V", "Lindus") == ("Agrippa", "V")
    assert find("Lindus", "Lindus") is None                                # no look-alike of itself


def test_the_supplements_own_title_first():
    find = cite_index([{"id": i, "filename": f, "title": t, "ws_page_start": p} for i, (f, t, p) in enumerate((
        ("a", "Adrastus", 37), ("b", "Adrāntus or Adrastus", 1430), ("c", "Adrastus", 1431), ("d", "C. Adrastus", 1432)))])
    assert find("Supplement, I", "a") == ("c", "I")
