"""S241: numărarea simbolurilor pe cuvânt, pe un text mic cu răspuns cunoscut."""

from module.tokenizer_bpe import TokenizerBPE
from unelte.simboluri_pe_cuvant import _taie, cuvinte, numara


def _tok_octeti():
    # fără lipiri: fiecare octet UTF-8 e un simbol
    return TokenizerBPE([], reguli="gpt2")


def test_cuvintele_dupa_regula():
    text = "Ana are 3 mere, (pere) a1b x_y „ș”"
    assert list(cuvinte(text)) == [
        ("Ana", "Ana"), (" are", "are"), (" mere", "mere"), ("pere", "pere"), (" a", "a"), ("b", "b"),
        (" x", "x"), ("y", "y"), ("ș", "ș")]


def test_numararea_cunoscuta():
    text = "ana are mere\nșa ana"
    r = numara(text, _tok_octeti(), prag_frecvent=1, cate_lungi=2)
    # ana 3, " are" 4, " mere" 5, „șa” 3 (ș = 2 octeți), " ana" 4
    assert r["cuvinte"] == 5
    assert r["simboluri_pe_cuvinte"] == 3 + 4 + 5 + 3 + 4
    assert r["medie_simboluri_pe_cuvant"] == 3.8
    assert r["mediana_simboluri_pe_cuvant"] == 4
    assert r["cuvinte_cu_spatiu_in_fata"] == 3
    assert r["parte_1_simbol"] == 0 and r["parte_3_sau_mai_multe"] == 1.0
    assert r["simboluri_pe_tot_textul"] == len(text.encode("utf-8"))
    assert r["cele_mai_lungi_frecvente"][0]["cuvant"] == "mere"


def test_taierea_la_margine_de_rand():
    date, taiat = _taie(b"abc\ndef\nghi\n", 9)
    assert (date, taiat) == (b"abc\ndef\n", True)
    assert _taie(b"abc\n", 9) == (b"abc\n", False)
