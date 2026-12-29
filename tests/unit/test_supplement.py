"""The Supplement read into the articles it continues (`anthon.supplement`)."""
import pytest

from anthon.supplement import CLOSE, END, HEADING, OPEN, START, join, pairs, placed

T = "«TITLE:«SC»%s«/SC»«/TITLE»"
VID = "(«I»Vid.«/I» Supplement.)"


def said(title, main, extra, own=None):
    return join(title, T % title + main, T % (own or title) + extra).replace(START, "").replace(END, "")


def test_an_article_that_only_points_becomes_the_supplements():
    assert said("Acesias", "«I»Vid.«/I» Supplement.«P»", "a physician.«P»", "Acĕsias") == (
        T % "Acĕsias" + HEADING + "a physician.«P»")


def test_the_supplement_stands_at_its_number():
    main = f"«ANCHOR:i|I»I. a town.—«ANCHOR:ii|II»II. A satrap. {VID}—«ANCHOR:iii|III»III. A king.«P»"
    assert said("Abas", main, "«ANCHOR:ii|II»II. a satrap of Syria.«P»") == (
        T % "Abas" + f"«ANCHOR:i|I»I. a town.—«ANCHOR:ii|II»II. A satrap.{OPEN}a satrap of Syria.{CLOSE}«P»"
        "«ANCHOR:iii|III»III. A king.«P»")


def test_numbers_that_only_point_and_one_the_dictionary_lacks():
    main = f"«ANCHOR:i|I»I. a sculptor.—«ANCHOR:ii|II»II., III. {VID}«P»"
    extra = "«ANCHOR:ii|II»II. a surname.—«ANCHOR:iii|III»III. a poet.—«ANCHOR:iv|IV»IV. a doctor.«P»"
    assert said("Acestor", main, extra) == (
        T % "Acestor" + f"«ANCHOR:i|I»I. a sculptor.{OPEN}«P»«ANCHOR:ii|II»II. a surname.«P»"
        f"«ANCHOR:iii|III»III. a poet.«P»«ANCHOR:iv|IV»IV. a doctor.{CLOSE}«P»")


def test_a_number_the_book_prints_twice_has_two_places():
    main = f"«ANCHOR:ii|II»II. a snake.—«ANCHOR:iii|III»III. A river.—III. {VID}«P»"
    assert said("Agathodæmon", main, "(X), «ANCHOR:iii|III»III. a mapmaker.«P»").endswith(
        f"A river.{OPEN}«P»«ANCHOR:supplement-iii|Supplement III»III. (X), a mapmaker.{CLOSE}«P»")


def test_a_supplement_without_numbers_and_its_other_name():
    main = "the surname of L. For an account of them «I»vid.«/I» Supplement.«P»"
    assert said("Ænobarbus", main, "a family.«P»", "Ahenobarbus") == (
        T % "Ænobarbus" + f"{main[:-3]}{OPEN}«SC»Ahenobarbus«/SC», a family.{CLOSE}«P»")


def test_a_familys_own_list_keeps_apart_from_the_articles_numbers():
    main = "«ANCHOR:i|I»I. a general.—«ANCHOR:ii|II»II. a family, «I»vid.«/I» Supplement.«P»"
    text = said("Albīnus", main, "a family.—«ANCHOR:i|I»I. the first.—«ANCHOR:iii|III»III. the third.«P»")
    assert "«ANCHOR:supplement-i|Supplement I»I. the first" in text and "«ANCHOR:iii|III»III. the third" in text


def test_a_number_with_no_place_is_never_dropped():
    with pytest.raises(ValueError):
        said("X", "«ANCHOR:iii|III»III. a king.«P»", "«ANCHOR:i|I»I. a town.«P»")


def test_the_pages_go_to_the_supplement_and_come_back():
    main = {"body": "a" * 100, "body_span": 100, "page_keys": [{"page": 10, "offset": 0, "sig": ""}]}
    extra = {"body": "b" * 50, "body_span": 50, "page_keys": [
        {"page": 1409, "offset": 0, "sig": ""}, {"page": 1410, "offset": 30, "sig": "next"}]}
    text, keys = placed("a" * 60 + START + "b" * 50 + END + "a" * 80, main, [extra], lambda t, at: t[at:at + 3])
    assert START not in text and len(text) == 190
    assert [(k["page"], k["offset"], k["sig"]) for k in keys] == [
        (10, 0, ""), (1409, 60, "bbb"), (1410, 90, "next"), (10, 110, "aaa")]


def test_an_added_number_before_one_that_only_points():
    main = f"«ANCHOR:i|I»I. a town. {VID}—«ANCHOR:iii|III»III. {VID}«P»"
    extra = "«ANCHOR:i|I»I. of Asia.—«ANCHOR:ii|II»II. a river.—«ANCHOR:iii|III»III. a king.«P»"
    assert said("X", main, extra) == (
        T % "X" + f"«ANCHOR:i|I»I. a town.{OPEN}of Asia.«P»«ANCHOR:ii|II»II. a river.«P»"
        f"«ANCHOR:iii|III»III. a king.{CLOSE}«P»")


def test_an_article_that_is_all_supplement_has_its_page_under_the_heading():
    main = {"body": "a" * 10, "body_span": 10, "page_keys": [{"page": 10, "offset": 0, "sig": ""}]}
    extra = {"body": "b" * 50, "body_span": 50, "page_keys": [{"page": 1409, "offset": 0, "sig": ""}]}
    _, keys = placed(HEADING + START + "b" * 50 + END, main, [extra], lambda t, at: t[at:at + 3])
    assert keys == [{"page": 1409, "offset": len(HEADING), "sig": "bbb"}]


def test_a_few_words_between_two_pieces_have_their_page_and_each_piece_its_own():
    main = {"body": "a" * 100, "body_span": 100, "page_keys": [{"page": 10, "offset": 0, "sig": ""}]}
    extra = {"body": "b" * 50, "body_span": 50, "page_keys": [{"page": 1409, "offset": 0, "sig": ""}]}
    _, keys = placed("a" * 60 + START + "b" * 20 + END + "a" * 9 + START + "b" * 30 + END, main, [extra],
                     lambda t, at: "x")
    assert [k["page"] for k in keys] == [10, 1409, 10, 1409]


def test_two_articles_that_name_one():
    rows = [{"id": i, "filename": f"01-{p:04d}-{i}.json", "title": t, "ws_page_start": p, "body_length": n,
             "body_start": s}
            for i, (p, t, n, s) in enumerate([(100, "Aleuadæ", 2, "Vid. Supplement."), (100, "Aleuas", 2, "Vid. Supplement."),
                                              (1449, "Aleuadæ and Aleuas", 900, "a family")])]
    joined, others = pairs(rows)
    assert joined == [(rows[0]["filename"], [rows[2]["filename"]])]
    assert others == {rows[1]["filename"]: rows[0]["filename"]}
