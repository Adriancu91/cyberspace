import json

from unelte.conv2_text import SEPARATOR, converteste, text_inregistrare
from unelte.examen_validari_ws import SEPARATOR as SEPARATOR_EXAMEN
from unelte.scurgeri_examen import texte_validare


def test_separatorul_e_al_examenului():
    assert SEPARATOR == SEPARATOR_EXAMEN


def test_doar_campurile_de_text_neschimbate():
    r = {"id": "x:1", "an": 2008, "intrebare": False, "prompt": "Text: ă î ș.\nÎntrebare: ce?", "raspuns": "da",
         "replici": ["Unu,  doi", "", 3], "licenta": "CC"}
    assert text_inregistrare(r) == "Text: ă î ș.\nÎntrebare: ce?\nda\nUnu,  doi"
    assert text_inregistrare({"text": "Bună ziua!"}) == "Bună ziua!"
    assert text_inregistrare({"id": "gol"}) == ""


def test_un_bloc_pe_inregistrare_citit_de_scurgeri(tmp_path):
    intrare = tmp_path / "s.jsonl"
    randuri = [{"text": "Prima propoziție."}, {"id": "fara text"}, {"replici": ["A: salut", "B: salut și ție"]}]
    intrare.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in randuri) + "\n", encoding="utf-8")
    iesire = tmp_path / "text" / "s.txt"
    assert converteste(intrare, iesire) == 2
    assert texte_validare(iesire, None) == ["Prima propoziție.", "A: salut\nB: salut și ție"]
