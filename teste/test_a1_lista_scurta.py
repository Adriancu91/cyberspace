"""Teste pentru unelte/a1_lista_scurta.py (S223): forma textului cu pasaje, tăierea, cheia, verdictul, paza EC-1."""
import json
from pathlib import Path

import pytest

from module.model_conversatie import intrebarea
from unelte import a1_lista_scurta as a1

RAD = Path(__file__).resolve().parent.parent


class TokLitere:
    """Un simbol = o literă."""

    def codifica(self, text):
        return [ord(c) for c in text]

    def decodeaza(self, ids):
        return "".join(chr(i) for i in ids)


TOK = TokLitere()


def test_fara_pasaje_e_exact_ec1():
    p, info = a1.prompt_cu_pasaje(TOK, "Cine?", None, 512)
    assert p == intrebarea("Cine?") and info == {"pasaje": 0, "taiat": 0}


def test_toate_incap_in_ordine_cu_rand_gol():
    p, info = a1.prompt_cu_pasaje(TOK, "Cine?", [" aa ", "bb", "cc"], 512)
    assert p == intrebarea("Cine?", "aa\n\nbb\n\ncc") and info == {"pasaje": 3, "taiat": 0}


def test_se_opreste_la_primul_care_nu_incape():
    baza = len(intrebarea("Q", "x" * 10))
    ctx = baza + a1.REZERVA  # încape exact primul (10 litere)
    p, info = a1.prompt_cu_pasaje(TOK, "Q", ["x" * 10, "y" * 50, "z"], ctx)
    assert info == {"pasaje": 1, "taiat": 0}
    assert "z" not in p  # nu sare peste al doilea ca să-l pună pe al treilea
    assert len(TOK.codifica(p)) <= ctx - a1.REZERVA


def test_primul_obligatoriu_taiat_din_dreapta():
    ctx = len(intrebarea("Q", "abcde")) + a1.REZERVA
    p, info = a1.prompt_cu_pasaje(TOK, "Q", ["abcdefghij", "k"], ctx)
    assert p == intrebarea("Q", "abcde") and info == {"pasaje": 1, "taiat": 1}


def test_aceeasi_regula_pentru_lista_si_control():
    ctx = 200
    pas = ["a" * 40, "b" * 40, "c" * 40]
    assert a1.prompt_cu_pasaje(TOK, "Q", pas, ctx)[1] == a1.prompt_cu_pasaje(TOK, "Q", pas[::-1], ctx)[1]


def test_cheia_cuvinte_intregi_fara_diacritice():
    assert a1.are_cheia("Sărutul este din 1965.", ["1965"])
    assert a1.are_cheia("A scris-o james joyce", ["James Joyce"])
    assert not a1.are_cheia("din 19650", ["1965"])


def _v(b, c):
    return {k: {"bpb": b[i], "cheie_procent": c[i]} for i, k in enumerate("012")}


def test_verdict_praguri():
    v = a1.verdict(_v((1.0, 0.89, 1.0), (20.0, 31.0, 20.0)), True)
    assert v["A-1a"] == "TRECE" and v["A-1b"] == "TRECE"
    v = a1.verdict(_v((1.0, 0.91, 1.0), (20.0, 29.0, 20.0)), True)
    assert v["A-1a"] == "NU TRECE" and v["A-1b"] == "NU TRECE"
    v = a1.verdict(_v((1.0, 0.85, 0.90), (20.0, 35.0, 30.0)), True)  # față de control nu ajunge
    assert v["A-1a"] == "NU TRECE" and v["A-1b"] == "NU TRECE"
    assert a1.verdict(_v((1.0, 0.5, 1.0), (0.0, 50.0, 0.0)), False)["A-1a"] == "nevalid"


def test_agrega():
    r = [{"biti": 8.0, "octeti": 4, "cheie_gasita": True}, {"biti": 4.0, "octeti": 4, "cheie_gasita": False}]
    a = a1.agrega(r)
    assert a["bpb"] == 1.5 and a["cheie"] == 1 and a["cheie_procent"] == 50.0


def test_intrebarile_din_repo_sunt_din_ec1_la_caracter():
    cale = RAD / "plan/a1/intrebari.jsonl"
    if not cale.exists():
        pytest.skip("plan/a1/intrebari.jsonl lipsește")
    assert a1.sha256(cale) == a1.SUMA_INTREBARI
    q = [json.loads(r) for r in cale.read_text(encoding="utf-8").splitlines() if r.strip()]
    assert len(q) == 247
    assert a1.paza_ec1(q)["ok"]


def test_refuza_iesire_existenta(tmp_path):
    f = tmp_path / "x.json"
    f.write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        a1.main(["noteaza", "--model", "nu-conteaza.pt", "--iesire", str(f)])
