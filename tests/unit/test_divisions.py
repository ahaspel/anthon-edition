"""The letters a reader browses by (`tools/divisions.py`)."""
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "divisions", Path(__file__).parents[2] / "tools" / "divisions.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_letters_run_in_the_books_order_with_its_parts_after_them():
    titles = [(19, "Abæ"), (20, "Æneas"), (300, "Babrĭus"), (301, "Azōtus"), (700, "Iacchus"),
              (705, "Jason"), (1380, "Ulysses"), (1385, "Vacca"), (1427, "Abas"),
              (1455, "AN ESSAY")]
    rows = [{"ws_page_start": p, "id": i, "title": t, "filename": f"{i}.json"}
            for i, (p, t) in enumerate(titles)]
    assert [(d["label"], d["first"]) for d in module.divisions(rows)] == [
        ("A", "0.json"), ("B", "2.json"), ("I, J", "4.json"), ("U, V", "6.json"),
        ("Supplement", "8.json"), ("Essay on Measures, Weights, and Moneys", "9.json")]
