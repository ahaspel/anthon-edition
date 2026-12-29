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
    """"Preceding article", in part II, is part I."""
    text = f"«TITLE:X«/TITLE»I. one.—II. two.—III. three. {VID} preceding article."
    assert [m[2] for m in cited_names(text)] == ["No. II"]
    assert [len(m) for m in cited_names(f"a man. {VID} preceding article.")] == [2]


def test_the_supplement_is_named_under_the_heading_only():
    assert cited_names(f"a man. {VID} Supplement. {VID} «SC»Supplement«/SC».") == []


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


def test_which_article_the_supplement_continues():
    rows = [{"filename": f, "title": t, "ws_page_start": p, "body_length": n} for f, t, p, n in (
        ("a", "Alexander", 123, 30), ("b", "Alexander", 127, 1779), ("c", "Alexander", 1450, 3900),
        ("d", "Adrastus", 37, 298), ("e", "Adrantus", 37, 2), ("f", "Adrantus or Adrastus", 1430, 90),
        ("g", "Adrastus", 1431, 600), ("h", "Aleuadæ", 105, 2), ("i", "Aleuas", 105, 2),
        ("j", "Aleuadæ and Aleuas", 1431, 300), ("k", "Ister", 691, 91), ("l", "Æthicus, Hister or Ister", 1433, 80))]
    assert {k: v for k, (_, v) in companions(rows).items()} == {
        "b": "c", "c": "b", "d": "g", "g": "d", "e": "f", "f": "e", "h": "j", "i": "j", "j": "h"}
    assert companions(rows)["b"][0] == "See Supplement" and companions(rows)["c"][0] == "See main article"


def test_a_second_man_of_the_name_goes_back_too():
    rows = [{"filename": f, "title": t, "ws_page_start": p, "body_length": 2} for f, t, p in (
        ("a", "Aculeo", 35), ("b", "Aculĕo", 1431), ("c", "C. Aculeo", 1432))]
    assert {k: v[1] for k, v in companions(rows).items()} == {"a": "b", "b": "a", "c": "a"}


def test_a_number_means_the_namesake_that_has_numbers():
    find = cite_index([{"id": i, "filename": f, "title": "Alexander", "ws_page_start": p, "body_length": n}
                       for i, (f, p, n) in enumerate((("a", 123, 30), ("b", 127, 1779), ("c", 1450, 3900)))]
                      + [{"id": 9, "filename": "t", "title": "Thebe", "ws_page_start": 1300}])
    assert find("Alexander I", "t") == ("b", "I") and find("Alexander", "t") == "a"
