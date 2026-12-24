"""anthon.boundaries: an article opens a paragraph with its title-word."""
from anthon.boundaries import ESSAY_LEAF, article_starts


def openings(stream, page_keys=((0, 19),)):
    return [stream[at:at + 24] for at in article_starts(stream, list(page_keys), [])]


def test_a_title_word_opening_a_paragraph_is_an_article():
    s = "{{sc|Abæ}}, I. a city of Phocis.\n\n{{sc|Abalus}}. ''Vid.'' Basilia.\n\nA second paragraph of it."
    assert openings(s) == ["{{sc|Abæ}}, I. a city of", "{{sc|Abalus}}. ''Vid.'' "]


def test_a_forename_s_initial_may_come_first():
    s = "{{sc|Acta}}, a place.\n\nC. {{sc|Aculeo}}, a Roman knight.\n\nM'. {{sc|Curius}}, a consul."
    assert [o[:12] for o in openings(s)] == ["{{sc|Acta}},", "C. {{sc|Acul", "M'. {{sc|Cur"]


def test_a_numbered_sub_entry_is_its_article_s():
    s = "{{sc|Castellum}}, I. {{sc|Castellum Arianorum}}, now ''Castel-Naudarey''.—II. {{sc|Castellum Baldum}}, now …"
    assert len(openings(s)) == 1


def test_a_paragraph_run_on_from_the_page_before_opens_nothing():
    # leaf 176: "the Darsi or / {{sc|Dardi}}": a page joins with one line break
    s = "{{sc|Apina}}, a city … the Darsi, or\n{{sc|Dardi}}, of Illyrian origin."
    assert len(openings(s, [(0, 175), (s.index("{{sc|Dardi"), 176)])) == 1


def test_an_unmarked_paragraph_or_a_bare_initial_opens_nothing():
    assert openings("The Egyptians, like the Hindus, had …\n\nC. Julius Cæsar was there.") == []


def test_the_essay_is_one_article_whatever_it_holds():
    s = "{{sc|Zygia}}, a surname of Juno.\n\n{{c|AN ESSAY}}\n\n{{sc|Roman Measures of Length}}, …"
    at = s.index("{{c|AN")
    assert article_starts(s, [(0, 1453), (at, ESSAY_LEAF)], []) == [0, at]
