"""anthon.titles: what an article is called, and where it ends."""
import pytest

from anthon.titles import article_end, title_end, title_qualifier


@pytest.mark.parametrize("opening, title", [
    ("{{sc|Abæ}}, I. a city of Phocis", "{{sc|Abæ}}"),
    ("{{sc|Crotōna}} or {{sc|Croto}} (Κρότων), now", "{{sc|Crotōna}} or {{sc|Croto}}"),
    ("{{sc|Castor}} and {{sc|Pollux}}, sons of", "{{sc|Castor}} and {{sc|Pollux}}"),
    ("{{sc|Adrĭa}}, {{sc|Atrĭa}}, or {{sc|Hadrĭa}}, I. in", "{{sc|Adrĭa}}, {{sc|Atrĭa}}, or {{sc|Hadrĭa}}"),
    ("{{sc|Donātus}}, {{sc|Ælius}}, I. a grammarian", "{{sc|Donātus}}, {{sc|Ælius}}"),
    ("C. {{sc|Aculeo}}, a Roman knight", "C. {{sc|Aculeo}}"),
    ("{{sc|Caligŭla}}, Caius Cæsar Germanicus, son of", "{{sc|Caligŭla}}"),
    ("{{sc|Abarnis}}, or -{{sc|us}}, I. a name", "{{sc|Abarnis}}"),              # an ending, not a name
    ("{{sc|Cleomĕnes}} I., king of Sparta", "{{sc|Cleomĕnes}}"),                  # the first of a list
    ("{{sc|Alexander}} III., surnamed the Great, son", "{{sc|Alexander}} III."),
    ("{{sc|Alexander}}, I. tyrant of Pheræ", "{{sc|Alexander}}"),
    ("{{c|AN}}\n\n{{c|ESSAY}}\n\n{{c|GREEKS AND ROMANS.}}\n\n{{c|THE}}", "{{c|AN}}\n\n{{c|ESSAY}}\n\n{{c|GREEKS AND ROMANS.}}"),
])
def test_the_title_is_the_run_of_small_capitals(opening, title):
    assert opening[:title_end(opening)] == title


def test_text_with_no_title_has_none():
    assert title_end("The Egyptians, like the Hindus, had") is None


def test_an_alexander_is_told_by_his_kingdom():
    assert title_qualifier("{{sc|Alexander}} I., surnamed Molossus, was brother") == "Epirus"
    assert title_qualifier("{{sc|Alexander}} II., son of Amyntas II. He was") == "Macedonia"
    assert title_qualifier("{{sc|Alexander}} II., son of Aristobulus II., was") == "Judæa"
    assert title_qualifier("{{sc|Alexander}}, I. tyrant of Pheræ") is None


def test_a_heading_over_the_next_article_is_not_this_ones():
    body = "{{sc|Azōtus}}, a city.\n\nMore of it, by Q."
    for heading in ("{{c|B.}}", "T.", "{{c|'''M.'''}}", "{{c|2. ''Kings of Epirus.''}}"):
        assert body[:article_end(body + "\n\n" + heading + "\n\n")] == body
    assert article_end(body) == len(body)
