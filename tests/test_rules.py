"""The Anthon's rule for worn type: lost stops restored, loose spaces closed."""
import pytest

from anthon.rules import worn_type


@pytest.mark.parametrize("printed, ours", [
    ("(''Liv'' , 2, 42.)", "(''Liv.'', 2, 42.)"),
    ("(''Plin'', 4, 7.)", "(''Plin.'', 4, 7.)"),
    ("2, 778, ''seqq'' ) But", "2, 778, ''seqq.'') But"),
    ("(''Cic. Fin.'' 5, 9 )", "(''Cic. Fin.'' 5, 9.)"),
    ("vol 2, p 358, ''not.''", "vol. 2, p. 358, ''not.''"),
    ("''l’Egypte'', &c , 1, 71", "''l’Egypte'', &c., 1, 71"),
    ("''Tacit.'', ''Hist'' . 4, 15 )", "''Tacit.'', ''Hist.'', 4, 15.)"),
    ("Mithradates I , of whom", "Mithradates I., of whom"),
    ("(''Aul. Gell.'', ''l. c''—", "(''Aul. Gell.'', ''l. c.''—"),
    ("(''Cæs.'', ''B. G'', 4, 20.)", "(''Cæs.'', ''B. G.'', 4, 20.)"),
    ("of Egypt ? Were", "of Egypt? Were"),
    ("or “ Gorge of the Aous”", "or “Gorge of the Aous”"),
    ("''Zoëga,de Obel.''", "''Zoëga, de Obel.''"),
])
def test_worn_type(printed, ours):
    assert worn_type(printed) == ours
    assert worn_type(ours) == ours


@pytest.mark.parametrize("text", [
    "on the the 13th of May",                       # a misprint stays
    "the foot is 24 : 25, as might",                # a ratio
    "“''not'',” and",
    "Arabic ''Phil'', “an elephant”",
    "''Das Theater zu Athen'', ''Berlin''",
    "the course of the Sein , he adds",             # a letter lost, not a stop
    "Twentieth “ . . . . . . 178",                  # ditto marks
    "{|\n|a ; b\n|}",
])
def test_left_alone(text):
    assert worn_type(text) == text


@pytest.mark.parametrize("printed, set_", [
    ("(Vid. Ptolemæus, XIV.)", "(''Vid.'' Ptolemæus, XIV.)"),
    ("(vid., however, remarks", "(''vid.'', however, remarks"),
    ("(''Vid'' Marius.)", "(''Vid.'' Marius.)"),
    ("(''Vid''. Emporiæ.)", "(''Vid.'' Emporiæ.)"),
    ("''Vid'', Cæsarea ad Argæum", "''Vid.'' Cæsarea ad Argæum"),
    ("''(Vid.'' Malia.)", "(''Vid.'' Malia.)"),
    ("(''Vid.'' Leda.)", "(''Vid.'' Leda.)"),
    ("(''Vid. Argonautæ.'')", "(''Vid. Argonautæ.'')"),
    ("''Antiochia Epidaphnes, vid.'' Daphne", "''Antiochia Epidaphnes, vid.'' Daphne"),
])
def test_vid_is_always_italic_with_its_stop(printed, set_):
    assert worn_type(printed) == set_ == worn_type(set_)
