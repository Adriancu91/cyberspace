import numpy as np

from unelte import lotul_caderii as lc


def test_pozitii_pasului_90290():
    p = lc.pozitii_pas(90290, adunare=2, lot=12)
    assert p[0] == 2_166_936 and p[-1] == 2_166_959 and len(p) == 24


def test_cel_mai_lung_sir():
    assert lc.cel_mai_lung_sir(np.array([1, 2, 2, 2, 3, 3])) == (3, 2)
    assert lc.cel_mai_lung_sir(np.array([7])) == (1, 7)
    assert lc.cel_mai_lung_sir(np.array([5, 5, 1, 1, 1, 1])) == (4, 1)


def test_masuri_si_sursa():
    x = np.array([10, 300, 300, 16383, 4000])
    m = lc.masuri(x, rare={4000}, eot=16383)
    assert m == {"sir_lung": 2, "sir_simbol": 300, "diferite": 4, "rare": 1, "octeti_bruti": 1, "endoftext": 1}
    surse = lc.surse_din_harta({"surse": [{"sursa": "a", "simbol_inceput": 0, "simbol_sfarsit": 10}],
                                "simboluri_total": 10}, 20)
    assert lc.sursa_la(surse, 3) == "a" and lc.sursa_la(surse, 15) == "conversatie" and lc.sursa_la(surse, 25) == "?"
